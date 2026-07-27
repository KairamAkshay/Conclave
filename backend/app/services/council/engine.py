"""
Conclave — Deliberation Engine Orchestrator

The core engine that wires the full Council pipeline:

Decision Engine → Token Economy → Router → Architect → Planner →
Experts (Sequential) → Devil's Advocate → Judge → Guardian → Synthesizer

Implements dynamic routing based on the Decision Engine's intelligence budget:
  - LOW:      Single model, skip council
  - MEDIUM:   Selected experts + Judge + Synthesizer (no DA, no Guardian)
  - HIGH:     Full council pipeline
  - CRITICAL: Full council + enhanced Guardian validation
"""

import logging
import time
import uuid
from typing import Optional

from app.services.council.constitution import ExpertRole, get_system_prompt
from app.services.council.experts import (
    DevilsAdvocateRunner,
    ExpertRegistry,
    ExpertRunner,
    JudgeRunner,
    PREFERRED_MODELS,
)
from app.services.council.models import (
    DeliberationState,
    ExpertTurn,
    ExplainabilityData,
)
from app.services.council.planner import PlannerAgent
from app.services.council.decision_engine import DecisionEngine, decision_engine, IntelligenceLevel
from app.services.council.token_economy import TokenEconomyEngine, token_economy_engine
from app.services.council.architect import ArchitectAgent
from app.services.council.guardian import GuardianAgent
from app.services.router.client import InferenceClient, ChatMessage

logger = logging.getLogger(__name__)


class CouncilEngine:
    """
    Orchestrates the entire deliberation pipeline.
    Maintains state incrementally so the API could eventually stream progress.
    """

    def __init__(self, client: Optional[InferenceClient] = None) -> None:
        if client is None:
            from app.services.router.smart_router import SmartRouter
            self.client = SmartRouter()
        else:
            self.client = client
            
        self.planner = PlannerAgent(self.client)
        self.expert_runner = ExpertRunner(self.client)
        self.da_runner = DevilsAdvocateRunner(self.client)
        self.judge_runner = JudgeRunner(self.client)
        self.architect_agent = ArchitectAgent(self.client)
        self.guardian_agent = GuardianAgent(self.client)

    async def run_deliberation(
        self,
        query: str,
        preferred_model: Optional[str] = None,
    ) -> DeliberationState:
        """
        Run the full Conclave AI Council deliberation pipeline.
        The pipeline is dynamically configured based on the Decision Engine output.
        """
        start_time = time.perf_counter()
        session_id = str(uuid.uuid4())
        state = DeliberationState(session_id=session_id, query=query)
        
        logger.info("=== Starting Deliberation [%s] ===", session_id)
        logger.info("Query: %s", query[:100].replace("\n", " ") + "...")

        # ── Step 0: Decision Engine ───────────────────────────────────────────
        state.add_timeline_event("decision_start", "Decision Engine analyzing query")
        decision = decision_engine.analyze(query)
        state.decision = decision.model_dump()
        state.add_timeline_event(
            "decision_complete",
            f"Intelligence: {decision.intelligence_level.value} | Type: {decision.task_type}",
            decision.duration_ms,
        )

        # ── Step 1: Token Economy Engine ──────────────────────────────────────
        state.add_timeline_event("token_economy_start", "Token Economy optimizing pipeline")
        economy = token_economy_engine.optimize(decision)
        state.token_economy = economy.model_dump()
        state.pipeline_mode = economy.pipeline_mode
        state.add_timeline_event(
            "token_economy_complete",
            f"Pipeline: {economy.pipeline_mode} | Budget: {economy.estimated_token_budget} tokens",
            economy.duration_ms,
        )

        pipeline = economy.pipeline_config

        # ── Step 2: Check environment ─────────────────────────────────────────
        await self._check_environment(state, preferred_model)
        if not state.ollama_available or not state.model_selected:
            state.total_duration_ms = (time.perf_counter() - start_time) * 1000
            return state

        model = state.model_selected

        # ── Handle SINGLE mode (skip council) ─────────────────────────────────
        if economy.pipeline_mode == "single":
            state.add_timeline_event("single_start", "Direct single-model response")
            try:
                response = await self.client.generate(
                    model=model,
                    prompt=query,
                    temperature=0.7,
                    task_type="single",
                )
                state.synthesizer_output = response
                state.add_timeline_event("single_complete", "Response generated")
            except Exception as e:
                logger.error("Single model response failed: %s", e)
                state.stage_errors.append(f"Single model failed: {e}")
                state.add_timeline_event("error", str(e))

            state.total_duration_ms = (time.perf_counter() - start_time) * 1000
            state.add_timeline_event("complete", "Deliberation complete", state.total_duration_ms)
            self._build_explainability(state, decision, economy)
            return state

        # ── Step 3: Architect (optional) ──────────────────────────────────────
        if pipeline.run_architect:
            state.add_timeline_event("architect_start", "Architect evaluating task")
            try:
                architect_result = await self.architect_agent.evaluate(
                    query=query,
                    model=model,
                    task_type=decision.task_type,
                    selected_experts=decision.required_experts,
                )
                state.architect = architect_result.model_dump()
                state.add_timeline_event(
                    "architect_complete",
                    f"Proceed: {architect_result.proceed}",
                    architect_result.duration_ms,
                )

                # If Architect says no and provides a simplification, use it
                if not architect_result.proceed and architect_result.simplification:
                    state.synthesizer_output = architect_result.simplification
                    state.total_duration_ms = (time.perf_counter() - start_time) * 1000
                    state.add_timeline_event("complete", "Architect provided simplified answer", state.total_duration_ms)
                    self._build_explainability(state, decision, economy)
                    return state
            except Exception as e:
                logger.warning("Architect failed, continuing: %s", e)
                state.stage_errors.append(f"Architect failed: {e}")

        # ── Step 4: Planner ───────────────────────────────────────────────────
        if pipeline.run_planner:
            try:
                state.add_timeline_event("plan_start", "Planner analyzing query")
                state.plan = await self.planner.plan(query, model)
                state.add_timeline_event(
                    "plan_complete",
                    f"Selected {len(state.plan.selected_experts)} experts",
                    state.plan.duration_ms,
                )
            except Exception as e:
                logger.exception("Planner failed fatally")
                state.stage_errors.append(f"Planner failed: {e}")
                state.total_duration_ms = (time.perf_counter() - start_time) * 1000
                return state

        # ── Step 5: Expert Execution ──────────────────────────────────────────
        if pipeline.run_experts:
            # Use decision engine's experts if planner didn't run or failed
            expert_names = (
                state.plan.selected_experts if state.plan
                else decision.required_experts
            )
            # Cap to max_experts from pipeline config
            expert_names = expert_names[:pipeline.max_experts]

            state.add_timeline_event("experts_start", f"Activating {', '.join(expert_names)}")
            expert_turns: list[ExpertTurn] = []
            
            for role_name in expert_names:
                role = ExpertRegistry.resolve(role_name)
                if not role:
                    logger.warning("Unknown expert role: %s", role_name)
                    continue
                    
                turn = await self.expert_runner.run(
                    role=role,
                    query=query,
                    model=model,
                )
                expert_turns.append(turn)
                if turn.error:
                    state.stage_errors.append(f"Expert {turn.display_name} failed: {turn.error}")
            
            state.expert_turns = expert_turns
            experts_duration = sum(t.duration_ms for t in expert_turns)
            state.add_timeline_event("experts_complete", f"{len(expert_turns)} experts replied", experts_duration)

            # Ensure we have at least one successful expert response
            if not any(not t.error and t.content for t in expert_turns):
                state.stage_errors.append("All experts failed to produce a response.")
                state.total_duration_ms = (time.perf_counter() - start_time) * 1000
                return state

        # ── Step 6: Devil's Advocate (optional) ───────────────────────────────
        if pipeline.run_devils_advocate and state.expert_turns:
            state.add_timeline_event("da_start", "Devil's Advocate challenging responses")
            state.devils_advocate = await self.da_runner.run(
                original_query=query,
                expert_turns=state.expert_turns,
                model=model,
            )
            if state.devils_advocate.error:
                state.stage_errors.append(f"Devil's Advocate failed: {state.devils_advocate.error}")
                
            state.add_timeline_event(
                "da_complete", 
                f"Critique verdict: {state.devils_advocate.verdict}", 
                state.devils_advocate.duration_ms,
            )

        # ── Step 7: Judge Synthesis ───────────────────────────────────────────
        if pipeline.run_judge and state.expert_turns:
            state.add_timeline_event("judge_start", "Judge synthesizing final verdict")
            da_content = (
                state.devils_advocate.content
                if state.devils_advocate and not state.devils_advocate.error
                else "No critique available."
            )
            state.judge = await self.judge_runner.run(
                original_query=query,
                expert_turns=state.expert_turns,
                da_critique=da_content,
                model=model,
            )
            if state.judge.error:
                state.stage_errors.append(f"Judge failed: {state.judge.error}")
                
            state.add_timeline_event(
                "judge_complete", 
                f"Consensus: {'Yes' if state.judge.consensus else 'No'}, Confidence: {state.judge.confidence:.2f}", 
                state.judge.duration_ms,
            )

        # ── Step 8: Guardian Validation (optional) ────────────────────────────
        if pipeline.run_guardian and state.judge and state.judge.synthesis:
            synthesis = state.judge.synthesis
            max_iterations = pipeline.max_guardian_iterations

            for iteration in range(1, max_iterations + 1):
                state.add_timeline_event("guardian_start", f"Guardian validation (iteration {iteration})")
                guardian_report = await self.guardian_agent.validate(
                    original_query=query,
                    synthesis=synthesis,
                    model=model,
                    task_type=decision.task_type,
                    iteration=iteration,
                )
                state.guardian = guardian_report.model_dump()
                state.add_timeline_event(
                    "guardian_complete",
                    f"Approved: {guardian_report.approved} | Quality: {guardian_report.quality_score:.2f}",
                    guardian_report.duration_ms,
                )

                if guardian_report.approved:
                    break

                # Guardian rejected — if we have iterations left, revise
                if iteration < max_iterations and guardian_report.revision_notes:
                    logger.info("Guardian rejected, requesting revision (iteration %d)", iteration)
                    state.add_timeline_event(
                        "guardian_revision",
                        f"Requesting revision: {guardian_report.revision_notes[:80]}",
                    )
                    # For now, we don't re-run experts. The Guardian's feedback is noted
                    # but we proceed. Full revision loops will be implemented in a future version.

        # ── Step 9: Synthesizer ───────────────────────────────────────────────
        if pipeline.run_synthesizer:
            state.add_timeline_event("synthesizer_start", "Synthesizer crafting final response")
            try:
                final_content = await self._run_synthesizer(query, state, model)
                state.synthesizer_output = final_content
                state.add_timeline_event("synthesizer_complete", "Final response ready")
            except Exception as e:
                logger.warning("Synthesizer failed, using Judge output: %s", e)
                if state.judge and state.judge.synthesis:
                    state.synthesizer_output = state.judge.synthesis
                state.stage_errors.append(f"Synthesizer failed: {e}")

        # ── Finish ────────────────────────────────────────────────────────────
        state.total_duration_ms = (time.perf_counter() - start_time) * 1000
        state.add_timeline_event("complete", "Deliberation complete", state.total_duration_ms)
        
        # Build explainability data
        self._build_explainability(state, decision, economy)

        # Save to memory in the background
        from app.services.intelligence.memory import ReasoningMemoryService
        import asyncio
        asyncio.create_task(ReasoningMemoryService.save_deliberation_outcome(state))
        
        logger.info(
            "=== Deliberation Complete [%s] | Mode: %s | Time: %.1fs ===", 
            session_id, state.pipeline_mode, state.total_duration_ms / 1000,
        )
        return state

    async def _run_synthesizer(
        self, query: str, state: DeliberationState, model: str
    ) -> str:
        """Run the Synthesizer to craft the final user-facing response."""
        system = get_system_prompt(ExpertRole.SYNTHESIZER)
        
        # Build context from available stages
        parts = [f"Original query: {query}"]
        
        if state.judge and state.judge.synthesis:
            parts.append(f"Judge synthesis:\n{state.judge.synthesis}")
        elif state.expert_turns:
            # No judge — use best expert response
            best = max(
                (t for t in state.expert_turns if not t.error and t.content),
                key=lambda t: len(t.content),
                default=None,
            )
            if best:
                parts.append(f"Best expert response ({best.display_name}):\n{best.content}")
        
        if state.guardian:
            guardian_notes = state.guardian.get("revision_notes", "")
            if guardian_notes:
                parts.append(f"Guardian notes: {guardian_notes}")

        prompt = "\n\n---\n\n".join(parts) + "\n\nCraft the final response for the user."

        return await self.client.generate(
            model=model,
            prompt=prompt,
            system=system,
            temperature=0.4,
            task_type="synthesizer",
        )

    def _build_explainability(
        self, state: DeliberationState, decision, economy
    ) -> None:
        """Build explainability data from all pipeline stages."""
        explain = ExplainabilityData()
        
        explain.why_this_model = f"Model '{state.model_selected}' selected based on availability and hardware capability."
        explain.decision_reasoning = decision.reasoning
        explain.token_economy_reasoning = economy.optimization_reasoning

        if decision.required_experts:
            explain.why_these_experts = (
                f"Experts [{', '.join(decision.required_experts)}] selected based on "
                f"task type '{decision.task_type}' in domain '{decision.domain}'."
            )

        explain.why_this_route = (
            f"Pipeline mode '{economy.pipeline_mode}' chosen based on "
            f"intelligence level {decision.intelligence_level.value} "
            f"(complexity: {decision.complexity}, risk: {decision.risk.value})."
        )

        if state.judge:
            explain.why_this_confidence = (
                f"Confidence {state.judge.confidence:.2f} based on expert agreement, "
                f"evidence quality, and DA critique severity."
            )

        if state.architect:
            explain.architect_reasoning = state.architect.get("reasoning", "")
        if state.guardian:
            explain.guardian_reasoning = (
                f"Quality score: {state.guardian.get('quality_score', 'N/A')}. "
                f"{'Approved' if state.guardian.get('approved') else 'Rejected'}."
            )

        state.explainability = explain

    async def _check_environment(self, state: DeliberationState, preferred_model: Optional[str]) -> None:
        """Verify inference environment is ready."""
        # For now, if we are in cloud mode, we just assume it's available.
        from app.api.v1.endpoints.settings import _IN_MEMORY_PREF
        if _IN_MEMORY_PREF == "cloud":
            state.ollama_available = True
            state.model_selected = "auto-cloud"
            state.add_timeline_event("init", "Using Cloud Provider")
            return
            
        # Check Ollama for local/hybrid
        from app.services.ollama_client import ollama_client
        status = await ollama_client.get_status()
        state.ollama_available = status.available
        
        if not status.available and _IN_MEMORY_PREF == "local":
            msg = f"Ollama service is unavailable: {status.error}"
            logger.error(msg)
            state.stage_errors.append(msg)
            state.add_timeline_event("error", msg)
            return
            
        prefs = [preferred_model] if preferred_model else PREFERRED_MODELS
        selected = await ollama_client.get_best_available_model(prefs)
        
        if not selected and _IN_MEMORY_PREF == "local":
            msg = "No suitable models installed in Ollama. Please install a model first."
            logger.error(msg)
            state.stage_errors.append(msg)
            state.add_timeline_event("error", msg)
            return
            
        if not selected:
            selected = "auto-cloud"
            
        state.model_selected = selected
        state.add_timeline_event("init", f"Using model: {selected}")
