"use client";

import { useState, useEffect } from "react";
import { profilesApi } from "@/lib/api";
import type { CouncilProfile } from "@/lib/types";
import { TopBar } from "@/components/layout/TopBar";
import { UserCog, Plus, Trash2, Edit3, CheckCircle, Shield, BrainCircuit, Flag, Gavel } from "lucide-react";

export default function ProfilesPage() {
  const [profiles, setProfiles] = useState<CouncilProfile[]>([]);
  const [activeId, setActiveId] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    setLoading(true);
    const [listRes, activeRes] = await Promise.all([
      profilesApi.listCouncil(),
      profilesApi.getActive()
    ]);
    
    if (listRes.success) setProfiles(listRes.data);
    if (activeRes.success) setActiveId(activeRes.data.active_profile_id);
    
    setLoading(false);
  };

  const handleSetActive = async (id: string) => {
    const res = await profilesApi.setActive(id);
    if (res.success) {
      setActiveId(id);
    }
  };

  const getRoleIcon = (roleName: string) => {
    if (roleName.includes("architect")) return <BrainCircuit size={14} />;
    if (roleName.includes("guardian")) return <Flag size={14} />;
    if (roleName.includes("judge")) return <Gavel size={14} />;
    if (roleName.includes("devils_advocate")) return <Shield size={14} />;
    return <UserCog size={14} />;
  };

  return (
    <div className="flex-1 flex flex-col h-full bg-base p-8 overflow-y-auto">
      <TopBar title="Council Profiles" subtitle="Configure and manage specialized AI councils" />

      <div className="max-w-5xl mx-auto w-full mt-6 space-y-6 stagger">
        <div className="flex justify-between items-center">
          <p className="text-secondary text-sm">
            Profiles allow you to assign specific models to different roles in the council pipeline. 
            Select an active profile to change how the intelligence orchestrator fulfills requests.
          </p>
          <button className="flex items-center gap-2 px-4 py-2 bg-inverted text-inverted hover:bg-inverted/90 rounded-full text-sm font-medium transition-colors">
            <Plus size={16} /> New Profile
          </button>
        </div>

        {loading ? (
          <div className="flex justify-center py-20">
            <div className="pulse-dot w-8 h-8 rounded-full bg-accent"></div>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {profiles.map(profile => (
              <div 
                key={profile.id}
                className={`glass p-6 rounded-2xl border transition-all ${
                  activeId === profile.id 
                    ? "border-accent shadow-[0_0_20px_rgba(255,106,0,0.1)]" 
                    : "border-default hover:border-subtle hover:shadow-md"
                }`}
              >
                <div className="flex justify-between items-start mb-4">
                  <div>
                    <h3 className="text-lg font-semibold flex items-center gap-2">
                      {profile.name}
                      {profile.is_default && (
                        <span className="text-[10px] uppercase tracking-wider bg-surface px-2 py-0.5 rounded-full border border-subtle">Default</span>
                      )}
                    </h3>
                    <p className="text-sm text-secondary mt-1">{profile.description}</p>
                  </div>
                  {activeId === profile.id ? (
                    <div className="flex items-center gap-1.5 text-sm font-medium text-accent bg-accent/10 px-3 py-1.5 rounded-full">
                      <CheckCircle size={14} /> Active
                    </div>
                  ) : (
                    <button 
                      onClick={() => handleSetActive(profile.id)}
                      className="text-sm font-medium text-secondary hover:text-primary px-3 py-1.5 rounded-full border border-subtle hover:bg-surface transition-colors"
                    >
                      Set Active
                    </button>
                  )}
                </div>

                <div className="space-y-3 mt-6">
                  <div className="text-xs uppercase tracking-wider font-semibold text-tertiary mb-2">Role Assignments</div>
                  {profile.role_assignments.map((assignment, i) => (
                    <div key={i} className="flex items-center justify-between p-2.5 rounded-lg bg-surface border border-subtle">
                      <div className="flex items-center gap-2 text-sm font-medium capitalize">
                        <span className="text-tertiary">{getRoleIcon(assignment.role)}</span>
                        {assignment.role.replace("_", " ")}
                      </div>
                      <div className="text-xs font-mono bg-base px-2 py-1 rounded border border-default text-secondary">
                        {assignment.model || "auto-select"}
                      </div>
                    </div>
                  ))}
                </div>

                {!profile.is_default && (
                  <div className="flex justify-end gap-2 mt-6 pt-4 border-t border-default">
                    <button className="p-2 text-tertiary hover:text-primary transition-colors">
                      <Edit3 size={16} />
                    </button>
                    <button className="p-2 text-tertiary hover:text-red-500 transition-colors">
                      <Trash2 size={16} />
                    </button>
                  </div>
                )}
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
