import React, { useState, useEffect, useRef } from 'react';
import {
  GraduationCap,
  LayoutDashboard,
  FileText,
  Mic,
  Briefcase,
  Target,
  TrendingUp,
  CheckCircle2,
  AlertTriangle,
  Sparkles,
  Clock,
  Award,
  RotateCcw,
  Send,
  Upload,
  ArrowRight,
  Info,
  ChevronDown,
  ChevronUp,
  Trash2,
  Play,
  Square,
  ShieldCheck,
  Zap,
  Volume2,
  User,
  Plus,
  X,
  Edit3,
  Check,
  FileCheck,
  Video
} from 'lucide-react';
import FaceInterviewTab from './components/FaceInterviewTab';

const API_BASE = '/api';

export default function App() {
  const [activeTab, setActiveTab] = useState('home');
  const [apiStatus, setApiStatus] = useState({ configured: false, loading: true });
  const [stats, setStats] = useState({
    total_interviews: 0,
    average_interview_score: null,
    highest_interview_score: null,
    latest_resume_score: null,
    latest_speech_score: null,
    total_resumes_analyzed: 0
  });

  // User Account Profile State
  const [userProfile, setUserProfile] = useState({
    name: 'Alex Rivera',
    email: 'alex.rivera@example.com',
    target_role: 'Software Engineer',
    experience_level: 'Undergraduate / Entry Level',
    bio: '',
    skills: [],
    resume_file_name: 'Alex_Rivera_Resume.pdf',
    resume_upload_date: '',
    resume_text: '',
    avatar_url: ''
  });
  const [showProfileModal, setShowProfileModal] = useState(false);

  // Fetch API status, dashboard stats, and user profile
  const fetchAllData = async () => {
    try {
      const [resStatus, resStats, resProfile] = await Promise.all([
        fetch(`${API_BASE}/status`).then(r => r.json()),
        fetch(`${API_BASE}/stats`).then(r => r.json()),
        fetch(`${API_BASE}/user/profile`).then(r => r.json())
      ]);
      setApiStatus({ configured: resStatus.api_configured, loading: false });
      setStats(resStats);
      setUserProfile(resProfile);
    } catch (e) {
      console.error('Failed to load initial data:', e);
      setApiStatus({ configured: false, loading: false });
    }
  };

  useEffect(() => {
    fetchAllData();
  }, [activeTab]);

  return (
    <div style={{ display: 'flex', minHeight: '100vh', backgroundColor: 'var(--bg-main)' }}>
      {/* SIDEBAR */}
      <aside style={{
        width: '275px',
        backgroundColor: '#ffffff',
        borderRight: '1px solid var(--border)',
        display: 'flex',
        flexDirection: 'column',
        padding: '1.4rem 1.2rem',
        position: 'sticky',
        top: 0,
        height: '100vh',
        zIndex: 50
      }}>
        {/* Brand Header */}
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', marginBottom: '1.8rem' }}>
          <div style={{
            background: 'linear-gradient(135deg, #2563eb, #7c3aed)',
            width: '42px',
            height: '42px',
            borderRadius: '12px',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            color: 'white',
            boxShadow: '0 4px 10px rgba(37, 99, 235, 0.3)'
          }}>
            <GraduationCap size={24} />
          </div>
          <div>
            <h2 style={{ fontSize: '1.25rem', fontWeight: 800, color: 'var(--text-main)', lineHeight: 1.1 }}>
              Coach<span style={{ color: 'var(--primary)' }}>.AI</span>
            </h2>
            <p style={{ fontSize: '0.75rem', color: 'var(--text-muted)', fontWeight: 600 }}>AI Interview Coach</p>
          </div>
        </div>

        {/* Logged In User Pill in Sidebar */}
        <div
          onClick={() => setShowProfileModal(true)}
          style={{
            backgroundColor: '#f8fafc',
            border: '1px solid var(--border)',
            borderRadius: '12px',
            padding: '0.75rem 0.9rem',
            marginBottom: '1.4rem',
            cursor: 'pointer',
            transition: 'all 0.15s ease'
          }}
          title="Click to view & edit your profile details"
        >
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.65rem' }}>
            <div style={{
              width: '36px',
              height: '36px',
              borderRadius: '50%',
              backgroundColor: '#eff6ff',
              color: '#2563eb',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              fontWeight: 700,
              fontSize: '0.9rem',
              border: '2px solid #bfdbfe'
            }}>
              {userProfile.name ? userProfile.name.charAt(0) : 'U'}
            </div>
            <div style={{ flex: 1, minWidth: 0 }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '4px' }}>
                <span style={{ fontSize: '0.88rem', fontWeight: 700, color: '#0f172a', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>
                  {userProfile.name}
                </span>
                <span style={{ width: '7px', height: '7px', borderRadius: '50%', backgroundColor: '#10b981' }} title="Logged in"></span>
              </div>
              <p style={{ fontSize: '0.74rem', color: '#64748b', margin: 0, whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>
                {userProfile.target_role}
              </p>
            </div>
            <Edit3 size={15} color="#94a3b8" />
          </div>
        </div>

        {/* Navigation Items */}
        <nav style={{ display: 'flex', flexDirection: 'column', gap: '0.35rem', flex: 1 }}>
          {[
            { id: 'home', label: 'Home Dashboard', icon: LayoutDashboard },
            { id: 'face-interview', label: 'AI Face Interview', icon: Video },
            { id: 'resume', label: 'Resume Analysis', icon: FileText },
            { id: 'speech', label: 'Speech Evaluation', icon: Mic },
            { id: 'interview', label: 'AI Mock Interview', icon: Briefcase },
            { id: 'readiness', label: 'Career Readiness', icon: Target },
            { id: 'progress', label: 'Progress Analytics', icon: TrendingUp }
          ].map(item => {
            const Icon = item.icon;
            const isActive = activeTab === item.id;
            return (
              <button
                key={item.id}
                onClick={() => setActiveTab(item.id)}
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  gap: '0.75rem',
                  padding: '0.7rem 1rem',
                  borderRadius: '10px',
                  border: 'none',
                  backgroundColor: isActive ? 'var(--primary-light)' : 'transparent',
                  color: isActive ? 'var(--primary)' : 'var(--text-muted)',
                  fontWeight: isActive ? 700 : 500,
                  fontSize: '0.92rem',
                  cursor: 'pointer',
                  transition: 'all 0.15s ease',
                  textAlign: 'left'
                }}
              >
                <Icon size={19} color={isActive ? 'var(--primary)' : 'var(--text-muted)'} />
                {item.label}
              </button>
            );
          })}
        </nav>

        {/* API Status Badge in Sidebar */}
        <div style={{
          backgroundColor: apiStatus.configured ? '#f0fdf4' : '#fef2f2',
          border: `1px solid ${apiStatus.configured ? '#bbf7d0' : '#fecaca'}`,
          borderRadius: '12px',
          padding: '0.85rem 1rem',
          marginTop: 'auto'
        }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
            <span style={{
              width: '9px',
              height: '9px',
              borderRadius: '50%',
              backgroundColor: apiStatus.configured ? '#22c55e' : '#ef4444',
              display: 'inline-block'
            }}></span>
            <span style={{
              fontSize: '0.82rem',
              fontWeight: 700,
              color: apiStatus.configured ? '#166534' : '#991b1b'
            }}>
              {apiStatus.configured ? 'Gemini AI Active' : 'API Key Required'}
            </span>
          </div>
          <p style={{ fontSize: '0.72rem', color: apiStatus.configured ? '#15803d' : '#b91c1c', marginTop: '0.25rem' }}>
            {apiStatus.configured ? 'Connected & ready for mock interviews' : 'Add GEMINI_API_KEY to .env file'}
          </p>
        </div>
      </aside>

      {/* MAIN CONTENT AREA */}
      <main style={{ flex: 1, padding: '2.2rem 3rem', maxWidth: '1200px', margin: '0 auto', width: '100%' }}>
        {/* Top Header Bar with Active Profile Shortcut */}
        <header style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.8rem' }}>
          <div>
            <span style={{ fontSize: '0.8rem', fontWeight: 700, color: '#2563eb', textTransform: 'uppercase', letterSpacing: '0.05em' }}>
              Student Career Workspace
            </span>
            <h2 style={{ fontSize: '1.45rem', fontWeight: 800, color: '#0f172a', margin: 0 }}>
              {activeTab === 'home' && `Welcome back, ${userProfile.name} 👋`}
              {activeTab === 'face-interview' && 'AI Face Interview Studio'}
              {activeTab === 'resume' && 'Resume Analysis & Skill Gap Audit'}
              {activeTab === 'speech' && 'Speech & Fluency Lab'}
              {activeTab === 'interview' && 'AI Mock Interview Session'}
              {activeTab === 'readiness' && 'Centralized Career Readiness'}
              {activeTab === 'progress' && 'Performance Analytics'}
            </h2>
          </div>

          <div style={{ display: 'flex', alignItems: 'center', gap: '0.85rem' }}>
            <button
              className="btn btn-secondary"
              onClick={() => setShowProfileModal(true)}
              style={{ padding: '0.5rem 1rem', fontSize: '0.85rem' }}
            >
              <User size={16} /> My Account & Skills ({userProfile.skills.length})
            </button>
          </div>
        </header>

        {activeTab === 'home' && (
          <HomeTab
            stats={stats}
            setActiveTab={setActiveTab}
            apiStatus={apiStatus}
            userProfile={userProfile}
            onOpenProfile={() => setShowProfileModal(true)}
          />
        )}
        {activeTab === 'face-interview' && (
          <FaceInterviewTab
            apiStatus={apiStatus}
            userProfile={userProfile}
            onSessionFinished={fetchAllData}
          />
        )}
        {activeTab === 'resume' && (
          <ResumeTab
            apiStatus={apiStatus}
            userProfile={userProfile}
            onAnalyzed={fetchAllData}
          />
        )}
        {activeTab === 'speech' && (
          <SpeechTab onEvaluated={fetchAllData} />
        )}
        {activeTab === 'interview' && (
          <InterviewTab
            apiStatus={apiStatus}
            userProfile={userProfile}
            onSessionFinished={fetchAllData}
            onOpenFaceInterview={() => setActiveTab('face-interview')}
          />
        )}
        {activeTab === 'readiness' && <ReadinessTab userProfile={userProfile} />}
        {activeTab === 'progress' && <ProgressTab stats={stats} onReset={fetchAllData} />}
      </main>

      {/* USER PROFILE & SKILLS MODAL */}
      {showProfileModal && (
        <UserProfileModal
          profile={userProfile}
          onClose={() => setShowProfileModal(false)}
          onProfileUpdated={fetchAllData}
        />
      )}
    </div>
  );
}


// ==============================================================================
// USER ACCOUNT & SKILLS MODAL COMPONENT
// ==============================================================================
function UserProfileModal({ profile, onClose, onProfileUpdated }) {
  const [name, setName] = useState(profile.name || '');
  const [email, setEmail] = useState(profile.email || '');
  const [targetRole, setTargetRole] = useState(profile.target_role || 'Software Engineer');
  const [experienceLevel, setExperienceLevel] = useState(profile.experience_level || 'Undergraduate / Entry Level');
  const [bio, setBio] = useState(profile.bio || '');
  const [skills, setSkills] = useState(profile.skills || []);
  const [newSkillInput, setNewSkillInput] = useState('');
  const [saving, setSaving] = useState(false);
  const [resumeUploading, setResumeUploading] = useState(false);
  const [saveSuccess, setSaveSuccess] = useState(false);

  // Add a skill
  const handleAddSkill = async (skillToAdd) => {
    const s = (skillToAdd || newSkillInput).trim();
    if (!s || skills.includes(s)) return;
    try {
      const res = await fetch(`${API_BASE}/user/skills/add`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ skill: s })
      });
      const data = await res.json();
      setSkills(data.skills);
      setNewSkillInput('');
      onProfileUpdated();
    } catch (e) {
      console.error(e);
    }
  };

  // Remove a skill
  const handleRemoveSkill = async (s) => {
    try {
      const res = await fetch(`${API_BASE}/user/skills/remove`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ skill: s })
      });
      const data = await res.json();
      setSkills(data.skills);
      onProfileUpdated();
    } catch (e) {
      console.error(e);
    }
  };

  // Save profile info
  const handleSaveProfile = async () => {
    setSaving(true);
    try {
      await fetch(`${API_BASE}/user/profile`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          name,
          email,
          target_role: targetRole,
          experience_level: experienceLevel,
          bio,
          skills
        })
      });
      setSaveSuccess(true);
      setTimeout(() => setSaveSuccess(false), 2000);
      onProfileUpdated();
    } catch (e) {
      console.error(e);
    } finally {
      setSaving(false);
    }
  };

  // Upload a new resume to user account
  const handleResumeUpload = async (e) => {
    const file = e.target.files[0];
    if (!file) return;
    setResumeUploading(true);
    const formData = new FormData();
    formData.append('file', file);
    try {
      const res = await fetch(`${API_BASE}/user/resume/upload`, {
        method: 'POST',
        body: formData
      });
      const data = await res.json();
      onProfileUpdated();
    } catch (e) {
      console.error(e);
    } finally {
      setResumeUploading(false);
    }
  };

  return (
    <div style={{
      position: 'fixed',
      top: 0,
      left: 0,
      width: '100vw',
      height: '100vh',
      backgroundColor: 'rgba(15, 23, 42, 0.65)',
      backdropFilter: 'blur(4px)',
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'center',
      zIndex: 1000
    }}>
      <div className="card animate-fade-in" style={{
        width: '680px',
        maxHeight: '90vh',
        overflowY: 'auto',
        backgroundColor: '#ffffff',
        padding: '2rem',
        borderRadius: '20px',
        position: 'relative'
      }}>
        {/* Close Button */}
        <button
          onClick={onClose}
          style={{
            position: 'absolute',
            top: '1.25rem',
            right: '1.25rem',
            background: 'none',
            border: 'none',
            cursor: 'pointer',
            color: '#64748b'
          }}
        >
          <X size={22} />
        </button>

        {/* Modal Header */}
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.85rem', marginBottom: '1.5rem' }}>
          <div style={{
            width: '48px',
            height: '48px',
            borderRadius: '50%',
            backgroundColor: '#eff6ff',
            color: '#2563eb',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            fontWeight: 800,
            fontSize: '1.2rem',
            border: '2px solid #bfdbfe'
          }}>
            {name ? name.charAt(0) : 'U'}
          </div>
          <div>
            <h3 style={{ fontSize: '1.35rem', fontWeight: 800, margin: 0, color: '#0f172a' }}>
              Candidate Account Profile
            </h3>
            <p style={{ fontSize: '0.85rem', color: '#64748b', margin: 0 }}>
              Logged in as <b>{email}</b>
            </p>
          </div>
        </div>

        {/* Form Fields */}
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem', marginBottom: '1.2rem' }}>
          <div>
            <label style={{ display: 'block', fontSize: '0.82rem', fontWeight: 700, marginBottom: '0.35rem' }}>Full Name:</label>
            <input type="text" value={name} onChange={e => setName(e.target.value)} />
          </div>
          <div>
            <label style={{ display: 'block', fontSize: '0.82rem', fontWeight: 700, marginBottom: '0.35rem' }}>Email Address:</label>
            <input type="text" value={email} onChange={e => setEmail(e.target.value)} />
          </div>
        </div>

        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem', marginBottom: '1.2rem' }}>
          <div>
            <label style={{ display: 'block', fontSize: '0.82rem', fontWeight: 700, marginBottom: '0.35rem' }}>Target Career Role:</label>
            <select value={targetRole} onChange={e => setTargetRole(e.target.value)}>
              {[
                'Software Engineer',
                'Frontend Developer',
                'Backend Developer',
                'Full-Stack Developer',
                'Data Scientist',
                'Data Analyst',
                'Machine Learning Engineer',
                'Cyber Security Analyst',
                'Cloud / DevOps Engineer',
                'Product Manager'
              ].map(r => <option key={r} value={r}>{r}</option>)}
            </select>
          </div>
          <div>
            <label style={{ display: 'block', fontSize: '0.82rem', fontWeight: 700, marginBottom: '0.35rem' }}>Experience Level:</label>
            <select value={experienceLevel} onChange={e => setExperienceLevel(e.target.value)}>
              <option value="Undergraduate / Entry Level">Undergraduate / Entry Level</option>
              <option value="Junior Engineer (1-2 yrs)">Junior Engineer (1-2 yrs)</option>
              <option value="Mid-Level (3-5 yrs)">Mid-Level (3-5 yrs)</option>
            </select>
          </div>
        </div>

        <div style={{ marginBottom: '1.4rem' }}>
          <label style={{ display: 'block', fontSize: '0.82rem', fontWeight: 700, marginBottom: '0.35rem' }}>Professional Bio / Career Goal:</label>
          <textarea rows={2} value={bio} onChange={e => setBio(e.target.value)} placeholder="Short candidate summary..." />
        </div>

        {/* SKILLS MANAGEMENT SECTION */}
        <div style={{ backgroundColor: '#f8fafc', border: '1px solid var(--border)', borderRadius: '14px', padding: '1.2rem', marginBottom: '1.4rem' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.65rem' }}>
            <span style={{ fontSize: '0.9rem', fontWeight: 700, color: '#0f172a' }}>
              My Profile Skills ({skills.length})
            </span>
            <span style={{ fontSize: '0.75rem', color: '#64748b' }}>Used to tailor mock interview questions</span>
          </div>

          {/* Current Skills Chips */}
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.45rem', marginBottom: '0.85rem' }}>
            {skills.map(s => (
              <span key={s} className="badge badge-blue" style={{ fontSize: '0.84rem', padding: '0.3rem 0.65rem' }}>
                {s}
                <X
                  size={14}
                  style={{ cursor: 'pointer', marginLeft: '4px' }}
                  onClick={() => handleRemoveSkill(s)}
                />
              </span>
            ))}
          </div>

          {/* Add Skill Input */}
          <div style={{ display: 'flex', gap: '0.5rem' }}>
            <input
              type="text"
              placeholder="Add skill (e.g. Kubernetes, Next.js, GraphQL)..."
              value={newSkillInput}
              onChange={e => setNewSkillInput(e.target.value)}
              onKeyDown={e => { if (e.key === 'Enter') { e.preventDefault(); handleAddSkill(); } }}
              style={{ padding: '0.45rem 0.8rem', fontSize: '0.88rem' }}
            />
            <button className="btn btn-secondary" onClick={() => handleAddSkill()} style={{ padding: '0.45rem 0.9rem' }}>
              <Plus size={16} /> Add
            </button>
          </div>

          {/* Quick Suggestions */}
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem', marginTop: '0.6rem', flexWrap: 'wrap' }}>
            <span style={{ fontSize: '0.74rem', color: '#64748b' }}>Popular:</span>
            {['TypeScript', 'GraphQL', 'AWS', 'Next.js', 'System Design'].map(p => (
              !skills.includes(p) && (
                <button
                  key={p}
                  onClick={() => handleAddSkill(p)}
                  style={{
                    background: 'white',
                    border: '1px solid #cbd5e1',
                    borderRadius: '9999px',
                    fontSize: '0.74rem',
                    padding: '2px 8px',
                    cursor: 'pointer',
                    color: '#475569'
                  }}
                >
                  + {p}
                </button>
              )
            ))}
          </div>
        </div>

        {/* UPLOADED RESUME SECTION */}
        <div style={{ backgroundColor: '#f5f3ff', border: '1px solid #ddd6fe', borderRadius: '14px', padding: '1.2rem', marginBottom: '1.5rem' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.5rem' }}>
            <span style={{ fontSize: '0.9rem', fontWeight: 700, color: '#5b21b6' }}>
              Attached Candidate Resume
            </span>
            <span style={{ fontSize: '0.75rem', color: '#7c3aed' }}>
              {profile.resume_upload_date ? `Uploaded: ${profile.resume_upload_date}` : 'Active'}
            </span>
          </div>

          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', backgroundColor: 'white', border: '1px solid #e9d5ff', borderRadius: '10px', padding: '0.75rem 1rem' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.6rem' }}>
              <FileCheck size={22} color="#7c3aed" />
              <div>
                <p style={{ margin: 0, fontWeight: 700, fontSize: '0.9rem', color: '#1e1b4b' }}>
                  {profile.resume_file_name || 'alex_rivera_resume.pdf'}
                </p>
                <p style={{ margin: 0, fontSize: '0.74rem', color: '#6b7280' }}>
                  Parsed and linked to active profile
                </p>
              </div>
            </div>

            <label className="btn btn-secondary" style={{ padding: '0.4rem 0.8rem', fontSize: '0.8rem', cursor: 'pointer' }}>
              {resumeUploading ? 'Uploading...' : 'Upload New (.pdf/.docx)'}
              <input type="file" accept=".pdf,.docx" style={{ display: 'none' }} onChange={handleResumeUpload} />
            </label>
          </div>
        </div>

        {/* Modal Actions */}
        <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '0.8rem' }}>
          <button className="btn btn-secondary" onClick={onClose}>
            Close
          </button>
          <button className="btn btn-primary" onClick={handleSaveProfile} disabled={saving}>
            {saveSuccess ? (
              <><Check size={16} /> Saved!</>
            ) : (
              saving ? 'Saving...' : 'Save Profile Changes'
            )}
          </button>
        </div>
      </div>
    </div>
  );
}


// ==============================================================================
// 1. HOME TAB (Updated with Logged-in Candidate Info)
// ==============================================================================
function HomeTab({ stats, setActiveTab, apiStatus, userProfile, onOpenProfile }) {
  return (
    <div className="animate-fade-in">
      {/* Hero Banner */}
      <div style={{
        background: 'linear-gradient(135deg, #2563eb 0%, #7c3aed 100%)',
        color: 'white',
        padding: '2.5rem',
        borderRadius: '20px',
        boxShadow: '0 12px 30px -5px rgba(37, 99, 235, 0.28)',
        marginBottom: '1.8rem'
      }}>
        <div style={{ display: 'inline-flex', alignItems: 'center', gap: '0.5rem', background: 'rgba(255,255,255,0.15)', padding: '0.35rem 0.85rem', borderRadius: '9999px', fontSize: '0.82rem', fontWeight: 600, marginBottom: '0.85rem' }}>
          <Sparkles size={15} /> Student Career Engineering
        </div>
        <h1 style={{ fontSize: '2.3rem', fontWeight: 800, color: 'white', marginBottom: '0.65rem', letterSpacing: '-0.02em' }}>
          Welcome back, {userProfile.name} 👋
        </h1>
        <p style={{ color: '#e2e8f0', fontSize: '1.05rem', maxWidth: '780px', lineHeight: 1.6, marginBottom: '1.5rem' }}>
          Your profile is currently configured for <b>{userProfile.target_role}</b>. Practice your technical interview questions, analyze your resume alignment, and evaluate your spoken delivery.
        </p>
        <div style={{ display: 'flex', gap: '0.85rem', flexWrap: 'wrap' }}>
          <button className="btn" style={{ backgroundColor: 'white', color: '#1d4ed8' }} onClick={() => setActiveTab('face-interview')}>
            <Video size={17} /> Start AI Face Interview
          </button>
          <button className="btn" style={{ backgroundColor: 'rgba(255,255,255,0.2)', color: 'white' }} onClick={() => setActiveTab('interview')}>
            <Briefcase size={17} /> Text Mock Interview
          </button>
          <button className="btn" style={{ backgroundColor: 'rgba(255,255,255,0.2)', color: 'white' }} onClick={() => setActiveTab('resume')}>
            <FileText size={17} /> Analyze My Resume
          </button>
        </div>
      </div>

      {/* Profile & Skills Quick Snapshot Card */}
      <div className="card" style={{ marginBottom: '2rem', display: 'grid', gridTemplateColumns: '2fr 1fr', gap: '1.5rem', alignItems: 'center' }}>
        <div>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '0.4rem' }}>
            <span style={{ fontSize: '0.85rem', fontWeight: 700, color: '#2563eb', textTransform: 'uppercase' }}>
              Logged-In Candidate Profile
            </span>
            <span className="badge badge-green" style={{ fontSize: '0.72rem' }}>Verified Account</span>
          </div>
          <h3 style={{ fontSize: '1.25rem', fontWeight: 800, color: '#0f172a', margin: '0 0 0.4rem 0' }}>
            {userProfile.name} • <span style={{ color: '#475569', fontWeight: 600, fontSize: '1.05rem' }}>{userProfile.target_role}</span>
          </h3>

          {/* User Skills Pills */}
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.35rem', marginTop: '0.5rem' }}>
            {userProfile.skills.map((s, i) => (
              <span key={i} className="badge badge-blue" style={{ fontSize: '0.78rem' }}>{s}</span>
            ))}
          </div>
        </div>

        <div style={{ textAlign: 'right', borderLeft: '1px solid var(--border)', paddingLeft: '1.5rem' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', justifyContent: 'flex-end', marginBottom: '0.4rem' }}>
            <FileCheck size={18} color="#7c3aed" />
            <span style={{ fontSize: '0.85rem', fontWeight: 700, color: '#0f172a' }}>{userProfile.resume_file_name}</span>
          </div>
          <p style={{ fontSize: '0.75rem', color: '#64748b', margin: '0 0 0.75rem 0' }}>
            Linked to active analysis engine
          </p>
          <button className="btn btn-secondary" style={{ padding: '0.4rem 0.8rem', fontSize: '0.8rem' }} onClick={onOpenProfile}>
            <Edit3 size={14} /> Edit Profile & Skills
          </button>
        </div>
      </div>

      {/* KPI Cards */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: '1.2rem', marginBottom: '2rem' }}>
        <div className="card" style={{ textAlign: 'center' }}>
          <span style={{ fontSize: '0.82rem', fontWeight: 700, color: 'var(--text-muted)', textTransform: 'uppercase' }}>Completed Interviews</span>
          <div style={{ fontSize: '2.4rem', fontWeight: 800, color: 'var(--primary)', margin: '0.3rem 0' }}>{stats.total_interviews}</div>
          <span style={{ fontSize: '0.78rem', color: 'var(--text-muted)' }}>Recorded sessions</span>
        </div>

        <div className="card" style={{ textAlign: 'center' }}>
          <span style={{ fontSize: '0.82rem', fontWeight: 700, color: 'var(--text-muted)', textTransform: 'uppercase' }}>Avg Interview Score</span>
          <div style={{ fontSize: '2.4rem', fontWeight: 800, color: '#10b981', margin: '0.3rem 0' }}>
            {stats.average_interview_score ? `${stats.average_interview_score}` : '—'}
            {stats.average_interview_score && <span style={{ fontSize: '1rem', color: '#94a3b8' }}> / 10</span>}
          </div>
          <span style={{ fontSize: '0.78rem', color: 'var(--text-muted)' }}>From scored answers</span>
        </div>

        <div className="card" style={{ textAlign: 'center' }}>
          <span style={{ fontSize: '0.82rem', fontWeight: 700, color: 'var(--text-muted)', textTransform: 'uppercase' }}>Resume Readiness</span>
          <div style={{ fontSize: '2.4rem', fontWeight: 800, color: '#7c3aed', margin: '0.3rem 0' }}>
            {stats.latest_resume_score ? `${stats.latest_resume_score}` : '—'}
            {stats.latest_resume_score && <span style={{ fontSize: '1rem', color: '#94a3b8' }}> / 100</span>}
          </div>
          <span style={{ fontSize: '0.78rem', color: 'var(--text-muted)' }}>Latest audit score</span>
        </div>

        <div className="card" style={{ textAlign: 'center' }}>
          <span style={{ fontSize: '0.82rem', fontWeight: 700, color: 'var(--text-muted)', textTransform: 'uppercase' }}>Speech Clarity</span>
          <div style={{ fontSize: '2.4rem', fontWeight: 800, color: '#2563eb', margin: '0.3rem 0' }}>
            {stats.latest_speech_score ? `${stats.latest_speech_score}` : '—'}
            {stats.latest_speech_score && <span style={{ fontSize: '1rem', color: '#94a3b8' }}> / 100</span>}
          </div>
          <span style={{ fontSize: '0.78rem', color: 'var(--text-muted)' }}>Acoustic delivery score</span>
        </div>
      </div>

      {/* Feature Grid */}
      <h3 style={{ fontSize: '1.35rem', fontWeight: 800, marginBottom: '1.2rem', color: 'var(--text-main)' }}>Practice Modules</h3>
      <div
        className="card"
        style={{
          cursor: 'pointer',
          marginBottom: '1.2rem',
          borderLeft: '6px solid #2563eb',
          background: 'linear-gradient(135deg, #ffffff 0%, #f5f3ff 100%)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          gap: '1.5rem',
          flexWrap: 'wrap'
        }}
        onClick={() => setActiveTab('face-interview')}
      >
        <div style={{ display: 'flex', alignItems: 'center', gap: '1.2rem', flex: 1, minWidth: '280px' }}>
          <div style={{ background: 'linear-gradient(135deg, #2563eb, #7c3aed)', width: '54px', height: '54px', borderRadius: '14px', display: 'flex', alignItems: 'center', justifyContent: 'center', color: 'white', flexShrink: 0 }}>
            <Video size={26} />
          </div>
          <div>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '0.25rem' }}>
              <h4 style={{ fontSize: '1.2rem', fontWeight: 800, margin: 0 }}>AI Face Interview (Camera + Eye Tracking + Tone)</h4>
              <span className="badge badge-purple" style={{ fontSize: '0.72rem' }}>Multimodal</span>
            </div>
            <p style={{ color: 'var(--text-muted)', fontSize: '0.9rem', lineHeight: 1.5, margin: 0 }}>
              Select your name, target role, and uploaded resume. Answer 5 tailored questions on camera while AI evaluates eye contact, face movement, speaking tone, pros, cons, and improvements.
            </p>
          </div>
        </div>
        <button className="btn btn-primary" style={{ flexShrink: 0 }}>
          Launch Studio <ArrowRight size={16} />
        </button>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, 1fr)', gap: '1.2rem' }}>
        <div className="card" style={{ cursor: 'pointer' }} onClick={() => setActiveTab('resume')}>
          <div style={{ background: '#eff6ff', width: '48px', height: '48px', borderRadius: '12px', display: 'flex', alignItems: 'center', justifyContent: 'center', color: '#2563eb', marginBottom: '1rem' }}>
            <FileText size={24} />
          </div>
          <h4 style={{ fontSize: '1.15rem', fontWeight: 700, marginBottom: '0.4rem' }}>Resume Analysis & Skill Gap Audit</h4>
          <p style={{ color: 'var(--text-muted)', fontSize: '0.9rem', lineHeight: 1.5 }}>
            Upload or analyze your profile resume. Evaluates credentials across a 5-part rubric (100 Pts), identifies missing prerequisites, and suggests quantified improvements.
          </p>
        </div>

        <div className="card" style={{ cursor: 'pointer' }} onClick={() => setActiveTab('speech')}>
          <div style={{ background: '#f5f3ff', width: '48px', height: '48px', borderRadius: '12px', display: 'flex', alignItems: 'center', justifyContent: 'center', color: '#7c3aed', marginBottom: '1rem' }}>
            <Mic size={24} />
          </div>
          <h4 style={{ fontSize: '1.15rem', fontWeight: 700, marginBottom: '0.4rem' }}>Speech & Fluency Evaluation</h4>
          <p style={{ color: 'var(--text-muted)', fontSize: '0.9rem', lineHeight: 1.5 }}>
            Record audio directly or upload WAV clips. Measures cadence (WPM), detects verbal fillers ('um', 'like', 'you know'), and calculates acoustic pauses.
          </p>
        </div>

        <div className="card" style={{ cursor: 'pointer' }} onClick={() => setActiveTab('interview')}>
          <div style={{ background: '#ecfdf5', width: '48px', height: '48px', borderRadius: '12px', display: 'flex', alignItems: 'center', justifyContent: 'center', color: '#059669', marginBottom: '1rem' }}>
            <Briefcase size={24} />
          </div>
          <h4 style={{ fontSize: '1.15rem', fontWeight: 700, marginBottom: '0.4rem' }}>AI Mock Interview</h4>
          <p style={{ color: 'var(--text-muted)', fontSize: '0.9rem', lineHeight: 1.5 }}>
            Drill 5 questions tailored by role and difficulty (Beginner, Intermediate, Advanced). Evaluated with STAR structure feedback and ideal model answers.
          </p>
        </div>

        <div className="card" style={{ cursor: 'pointer' }} onClick={() => setActiveTab('readiness')}>
          <div style={{ background: '#fffbeb', width: '48px', height: '48px', borderRadius: '12px', display: 'flex', alignItems: 'center', justifyContent: 'center', color: '#d97706', marginBottom: '1rem' }}>
            <Target size={24} />
          </div>
          <h4 style={{ fontSize: '1.15rem', fontWeight: 700, marginBottom: '0.4rem' }}>Centralized Career Readiness</h4>
          <p style={{ color: 'var(--text-muted)', fontSize: '0.9rem', lineHeight: 1.5 }}>
            Synthesizes your Resume (30%), Speech Clarity (30%), and Mock Interview Performance (40%) into a unified readiness score with personalized multi-week learning roadmaps.
          </p>
        </div>
      </div>
    </div>
  );
}


// ==============================================================================
// 2. RESUME ANALYSIS TAB (Updated with Profile Auto-Sync)
// ==============================================================================
function ResumeTab({ apiStatus, userProfile, onAnalyzed }) {
  const [targetRole, setTargetRole] = useState(userProfile.target_role || 'Software Engineer');
  const [candidateName, setCandidateName] = useState(userProfile.name || 'Alex Rivera');
  const [selectedFile, setSelectedFile] = useState(null);
  const [loading, setLoading] = useState(false);
  const [errorMsg, setErrorMsg] = useState(null);
  const [analysisResult, setAnalysisResult] = useState(null);

  const handleAnalyze = async (useProfileResume = false) => {
    setErrorMsg(null);
    setLoading(true);

    const formData = new FormData();
    formData.append('target_role', targetRole);
    formData.append('candidate_name', candidateName);

    if (useProfileResume) {
      formData.append('sample_text', userProfile.resume_text || 'Alex Rivera resume...');
    } else if (selectedFile) {
      formData.append('file', selectedFile);
    } else {
      setErrorMsg('Please select a PDF/DOCX file or click "Analyze My Profile Resume".');
      setLoading(false);
      return;
    }

    try {
      const res = await fetch(`${API_BASE}/resume/analyze`, {
        method: 'POST',
        body: formData
      });
      const data = await res.json();
      if (!res.ok) {
        throw new Error(data.detail || 'Analysis request failed.');
      }
      setAnalysisResult(data);
      if (onAnalyzed) onAnalyzed();
    } catch (e) {
      setErrorMsg(e.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="animate-fade-in">
      {/* Attached Profile Resume Alert Banner */}
      <div style={{
        backgroundColor: '#f5f3ff',
        border: '1px solid #ddd6fe',
        borderRadius: '12px',
        padding: '0.85rem 1.2rem',
        marginBottom: '1.5rem',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between'
      }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.65rem' }}>
          <FileCheck size={20} color="#7c3aed" />
          <span style={{ fontSize: '0.88rem', color: '#4c1d95', fontWeight: 600 }}>
            Active Profile Resume: <b>{userProfile.resume_file_name || 'Alex_Rivera_Resume.pdf'}</b> (Candidate: {userProfile.name})
          </span>
        </div>
        <button
          className="btn btn-secondary"
          style={{ padding: '0.35rem 0.85rem', fontSize: '0.8rem', backgroundColor: 'white' }}
          onClick={() => handleAnalyze(true)}
          disabled={loading}
        >
          <Sparkles size={14} /> Analyze My Profile Resume Now
        </button>
      </div>

      <div style={{ marginBottom: '1.8rem' }}>
        <h2 style={{ fontSize: '1.8rem', fontWeight: 800 }}>Resume Analysis & Skill Gap Audit</h2>
        <p style={{ color: 'var(--text-muted)' }}>
          Extracts technical credentials, matches requirements against your chosen job role, and calculates your readiness score out of 100.
        </p>
      </div>

      {errorMsg && (
        <div style={{ backgroundColor: '#fef2f2', border: '1px solid #fecaca', borderRadius: '12px', padding: '1rem', color: '#b91c1c', marginBottom: '1.5rem', display: 'flex', alignItems: 'center', gap: '0.6rem' }}>
          <AlertTriangle size={20} />
          <span>{errorMsg}</span>
        </div>
      )}

      {/* Form Card */}
      <div className="card" style={{ marginBottom: '2rem' }}>
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1.2rem', marginBottom: '1.2rem' }}>
          <div>
            <label style={{ display: 'block', fontSize: '0.85rem', fontWeight: 700, marginBottom: '0.4rem', color: 'var(--text-main)' }}>
              Target Job Role:
            </label>
            <select value={targetRole} onChange={e => setTargetRole(e.target.value)}>
              {[
                'Software Engineer',
                'Frontend Developer',
                'Backend Developer',
                'Full-Stack Developer',
                'Data Scientist',
                'Data Analyst',
                'Machine Learning Engineer',
                'Cyber Security Analyst',
                'Cloud / DevOps Engineer',
                'Product Manager'
              ].map(r => <option key={r} value={r}>{r}</option>)}
            </select>
          </div>

          <div>
            <label style={{ display: 'block', fontSize: '0.85rem', fontWeight: 700, marginBottom: '0.4rem', color: 'var(--text-main)' }}>
              Candidate Name:
            </label>
            <input
              type="text"
              value={candidateName}
              onChange={e => setCandidateName(e.target.value)}
            />
          </div>
        </div>

        {/* Upload Dropzone */}
        <div style={{
          border: '2px dashed var(--border)',
          borderRadius: '14px',
          padding: '2rem',
          textAlign: 'center',
          backgroundColor: '#fafafa',
          marginBottom: '1.2rem'
        }}>
          <Upload size={36} color="var(--primary)" style={{ margin: '0 auto 0.6rem auto' }} />
          <p style={{ fontWeight: 600, color: 'var(--text-main)', marginBottom: '0.3rem' }}>
            {selectedFile ? `Selected: ${selectedFile.name}` : 'Upload a new resume document (PDF or DOCX)'}
          </p>
          <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)', marginBottom: '1rem' }}>
            Text-based PDF or Word .docx format supported
          </p>
          <input
            type="file"
            id="resumeFileInput"
            accept=".pdf,.docx"
            style={{ display: 'none' }}
            onChange={e => setSelectedFile(e.target.files[0])}
          />
          <div style={{ display: 'flex', justifyContent: 'center', gap: '0.8rem' }}>
            <label htmlFor="resumeFileInput" className="btn btn-secondary">
              Browse Files
            </label>
            <button className="btn btn-secondary" onClick={() => handleAnalyze(true)}>
              Use Profile Resume
            </button>
          </div>
        </div>

        <button
          className="btn btn-primary"
          style={{ width: '100%', padding: '0.8rem' }}
          disabled={loading}
          onClick={() => handleAnalyze(false)}
        >
          {loading ? (
            <>
              <Clock size={18} className="animate-spin" /> Analyzing with Gemini AI...
            </>
          ) : (
            <>
              <Sparkles size={18} /> Analyze Resume
            </>
          )}
        </button>
      </div>

      {/* Analysis Result Display */}
      {analysisResult && (
        <div className="animate-fade-in" style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
          {/* Top Score Banner */}
          <div className="card" style={{ display: 'grid', gridTemplateColumns: '260px 1fr', gap: '2rem', alignItems: 'center' }}>
            <div style={{ textAlign: 'center', borderRight: '1px solid var(--border)', paddingRight: '1.5rem' }}>
              <span style={{ fontSize: '0.85rem', fontWeight: 700, color: 'var(--text-muted)', textTransform: 'uppercase' }}>Overall Readiness</span>
              <div style={{
                fontSize: '3.6rem',
                fontWeight: 800,
                color: analysisResult.resume_score >= 80 ? '#10b981' : (analysisResult.resume_score >= 65 ? '#2563eb' : '#ef4444'),
                lineHeight: 1.1
              }}>
                {analysisResult.resume_score}
                <span style={{ fontSize: '1.3rem', color: '#94a3b8' }}> / 100</span>
              </div>
              <span className="badge badge-blue" style={{ marginTop: '0.5rem' }}>
                Role: {analysisResult.target_role}
              </span>
            </div>

            <div>
              <h4 style={{ fontSize: '1rem', fontWeight: 700, marginBottom: '0.6rem' }}>Rubric Score Breakdown (100 Pts):</h4>
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '0.6rem', fontSize: '0.88rem' }}>
                <div>Skills Match: <b>{analysisResult.score_breakdown.skills_match}</b> / 35 pts</div>
                <div>Experience Depth: <b>{analysisResult.score_breakdown.experience_depth}</b> / 25 pts</div>
                <div>Education & Foundation: <b>{analysisResult.score_breakdown.education}</b> / 15 pts</div>
                <div>Measurable Impact: <b>{analysisResult.score_breakdown.measurable_impact}</b> / 15 pts</div>
                <div>Structure & Formatting: <b>{analysisResult.score_breakdown.formatting_structure}</b> / 10 pts</div>
              </div>
            </div>
          </div>

          {/* Identified vs Missing Skills */}
          <div className="card">
            <h4 style={{ fontSize: '1.05rem', fontWeight: 700, color: '#1e3a8a', marginBottom: '0.7rem' }}>
              Matched Technical & Soft Skills:
            </h4>
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.4rem', marginBottom: '1.2rem' }}>
              {analysisResult.technical_skills.map((sk, i) => (
                <span key={i} className="badge badge-blue">✓ {sk}</span>
              ))}
              {analysisResult.soft_skills.map((ssk, i) => (
                <span key={i} className="badge badge-purple">★ {ssk}</span>
              ))}
            </div>

            <h4 style={{ fontSize: '1.05rem', fontWeight: 700, color: '#991b1b', marginBottom: '0.7rem' }}>
              Missing Prerequisites for {analysisResult.target_role}:
            </h4>
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.4rem' }}>
              {analysisResult.missing_skills.map((msk, i) => (
                <span key={i} className="badge badge-red">+ {msk}</span>
              ))}
            </div>
          </div>

          {/* Strengths & Weaknesses */}
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1.5rem' }}>
            <div className="card" style={{ borderLeft: '4px solid #10b981' }}>
              <h4 style={{ color: '#065f46', fontSize: '1.05rem', fontWeight: 700, marginBottom: '0.7rem' }}>
                ✨ Key Resume Strengths
              </h4>
              <ul style={{ paddingLeft: '1.2rem', color: '#334155', fontSize: '0.9rem', lineHeight: 1.6 }}>
                {analysisResult.strengths.map((s, i) => <li key={i}>{s}</li>)}
              </ul>
            </div>

            <div className="card" style={{ borderLeft: '4px solid #7c3aed' }}>
              <h4 style={{ color: '#5b21b6', fontSize: '1.05rem', fontWeight: 700, marginBottom: '0.7rem' }}>
                🎯 Actionable Improvement Suggestions
              </h4>
              <ul style={{ paddingLeft: '1.2rem', color: '#334155', fontSize: '0.9rem', lineHeight: 1.6 }}>
                {analysisResult.suggestions.map((sug, i) => <li key={i}>{sug}</li>)}
              </ul>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}


// ==============================================================================
// 3. SPEECH EVALUATION TAB
// ==============================================================================
function SpeechTab({ onEvaluated }) {
  const [isRecording, setIsRecording] = useState(false);
  const [recordingSeconds, setRecordingSeconds] = useState(0);
  const [audioBlob, setAudioBlob] = useState(null);
  const [manualText, setManualText] = useState('');
  const [loading, setLoading] = useState(false);
  const [speechResult, setSpeechResult] = useState(null);
  const [errorMsg, setErrorMsg] = useState(null);

  const mediaRecorderRef = useRef(null);
  const audioChunksRef = useRef([]);
  const timerRef = useRef(null);

  const startRecording = async () => {
    setErrorMsg(null);
    audioChunksRef.current = [];
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      const mediaRecorder = new MediaRecorder(stream);
      mediaRecorderRef.current = mediaRecorder;

      mediaRecorder.ondataavailable = e => {
        if (e.data.size > 0) audioChunksRef.current.push(e.data);
      };

      mediaRecorder.onstop = () => {
        const blob = new Blob(audioChunksRef.current, { type: 'audio/wav' });
        setAudioBlob(blob);
      };

      mediaRecorder.start();
      setIsRecording(true);
      setRecordingSeconds(0);
      timerRef.current = setInterval(() => {
        setRecordingSeconds(sec => sec + 1);
      }, 1000);
    } catch (e) {
      setErrorMsg('Microphone access denied or not supported in this browser. You can enter your spoken text manually below.');
    }
  };

  const stopRecording = () => {
    if (mediaRecorderRef.current && isRecording) {
      mediaRecorderRef.current.stop();
      mediaRecorderRef.current.stream.getTracks().forEach(track => track.stop());
      setIsRecording(false);
      clearInterval(timerRef.current);
    }
  };

  const handleEvaluate = async () => {
    setLoading(true);
    setErrorMsg(null);

    const formData = new FormData();
    if (audioBlob) {
      formData.append('file', audioBlob, 'mic_recording.wav');
      formData.append('duration_sec', Math.max(5, recordingSeconds));
    } else if (manualText.trim()) {
      formData.append('transcript', manualText.trim());
      formData.append('duration_sec', 25.0);
    } else {
      setErrorMsg('Please record speech or enter a transcript to evaluate.');
      setLoading(false);
      return;
    }

    try {
      const res = await fetch(`${API_BASE}/speech/evaluate`, {
        method: 'POST',
        body: formData
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || 'Speech evaluation failed.');
      if (data.error) throw new Error(data.message);
      setSpeechResult(data);
      if (onEvaluated) onEvaluated();
    } catch (e) {
      setErrorMsg(e.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="animate-fade-in">
      <div style={{ marginBottom: '1.8rem' }}>
        <h2 style={{ fontSize: '1.8rem', fontWeight: 800 }}>Speech & Fluency Lab</h2>
        <p style={{ color: 'var(--text-muted)' }}>
          Practice speaking interview answers aloud. Converts audio into text, calculates your speaking pace (WPM), detects verbal filler crutches ('um', 'like', 'you know'), and analyzes acoustic pauses.
        </p>
      </div>

      {errorMsg && (
        <div style={{ backgroundColor: '#fef2f2', border: '1px solid #fecaca', borderRadius: '12px', padding: '1rem', color: '#b91c1c', marginBottom: '1.5rem', display: 'flex', alignItems: 'center', gap: '0.6rem' }}>
          <AlertTriangle size={20} />
          <span>{errorMsg}</span>
        </div>
      )}

      {/* Recording & Input Card */}
      <div className="card" style={{ marginBottom: '2rem' }}>
        <div style={{ textAlign: 'center', padding: '1.5rem 0' }}>
          <div style={{
            width: '90px',
            height: '90px',
            borderRadius: '50%',
            backgroundColor: isRecording ? '#fee2e2' : 'var(--primary-light)',
            color: isRecording ? '#dc2626' : 'var(--primary)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            margin: '0 auto 1.2rem auto',
            boxShadow: isRecording ? '0 0 0 10px rgba(239, 68, 68, 0.2)' : 'none',
            transition: 'all 0.2s ease'
          }}>
            <Mic size={40} />
          </div>

          <h3 style={{ fontSize: '1.3rem', fontWeight: 700, marginBottom: '0.4rem' }}>
            {isRecording ? `Recording... (${recordingSeconds}s)` : (audioBlob ? 'Audio Recorded!' : 'Record Answer (15 - 45s)')}
          </h3>
          <p style={{ color: 'var(--text-muted)', fontSize: '0.9rem', maxWidth: '450px', margin: '0 auto 1.5rem auto' }}>
            Answer an interview question out loud. Our DSP will measure cadence, verbal hesitation, and acoustic clarity.
          </p>

          <div style={{ display: 'flex', justifyContent: 'center', gap: '0.85rem' }}>
            {!isRecording ? (
              <button className="btn btn-primary" onClick={startRecording}>
                <Play size={18} /> Start Recording
              </button>
            ) : (
              <button className="btn btn-danger" onClick={stopRecording}>
                <Square size={18} /> Stop Recording
              </button>
            )}

            {audioBlob && (
              <button className="btn btn-secondary" onClick={() => { setAudioBlob(null); setRecordingSeconds(0); }}>
                <RotateCcw size={16} /> Reset
              </button>
            )}
          </div>

          {audioBlob && (
            <div style={{ marginTop: '1.2rem' }}>
              <audio controls src={URL.createObjectURL(audioBlob)} style={{ margin: '0 auto' }} />
            </div>
          )}
        </div>

        {/* Manual Fallback */}
        <div style={{ borderTop: '1px solid var(--border)', paddingTop: '1.2rem', marginTop: '1.2rem' }}>
          <label style={{ display: 'block', fontSize: '0.85rem', fontWeight: 700, marginBottom: '0.4rem' }}>
            Or test with transcript text:
          </label>
          <textarea
            rows={3}
            placeholder="e.g. Um, so basically in my last project, like we had about 10,000 users and query performance was getting slow..."
            value={manualText}
            onChange={e => setManualText(e.target.value)}
          />
        </div>

        <button
          className="btn btn-primary"
          style={{ width: '100%', marginTop: '1.2rem', padding: '0.8rem' }}
          disabled={loading || (!audioBlob && !manualText.trim())}
          onClick={handleEvaluate}
        >
          {loading ? 'Evaluating Speech Metrics...' : 'Evaluate Spoken Delivery'}
        </button>
      </div>

      {/* Result Metrics */}
      {speechResult && (
        <div className="animate-fade-in" style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: '1.2rem' }}>
            <div className="card" style={{ textAlign: 'center' }}>
              <span style={{ fontSize: '0.82rem', fontWeight: 700, color: 'var(--text-muted)' }}>Speaking Pace</span>
              <div style={{ fontSize: '2.4rem', fontWeight: 800, color: speechResult.pace_color, margin: '0.2rem 0' }}>
                {speechResult.wpm}
              </div>
              <span className="badge" style={{ backgroundColor: '#f1f5f9', color: speechResult.pace_color }}>
                {speechResult.pace_status}
              </span>
            </div>

            <div className="card" style={{ textAlign: 'center' }}>
              <span style={{ fontSize: '0.82rem', fontWeight: 700, color: 'var(--text-muted)' }}>Filler Words</span>
              <div style={{ fontSize: '2.4rem', fontWeight: 800, color: speechResult.filler_count <= 2 ? '#10b981' : '#ef4444', margin: '0.2rem 0' }}>
                {speechResult.filler_count}
              </div>
              <span style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>
                {speechResult.filler_percentage}% of speech
              </span>
            </div>

            <div className="card" style={{ textAlign: 'center' }}>
              <span style={{ fontSize: '0.82rem', fontWeight: 700, color: 'var(--text-muted)' }}>Clarity Score</span>
              <div style={{ fontSize: '2.4rem', fontWeight: 800, color: '#7c3aed', margin: '0.2rem 0' }}>
                {speechResult.clarity_score}
                <span style={{ fontSize: '1rem', color: '#94a3b8' }}> / 100</span>
              </div>
              <span style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>Communication index</span>
            </div>

            <div className="card" style={{ textAlign: 'center' }}>
              <span style={{ fontSize: '0.82rem', fontWeight: 700, color: 'var(--text-muted)' }}>Word Count & Time</span>
              <div style={{ fontSize: '2.4rem', fontWeight: 800, color: '#0f172a', margin: '0.2rem 0' }}>
                {speechResult.word_count}
              </div>
              <span style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>
                ~{speechResult.duration_sec}s duration
              </span>
            </div>
          </div>

          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1.5rem' }}>
            <div className="card">
              <h4 style={{ fontSize: '1.05rem', fontWeight: 700, marginBottom: '0.6rem' }}>Transcribed Speech</h4>
              <p style={{ fontStyle: 'italic', color: '#334155', lineHeight: 1.6, marginBottom: '1rem' }}>
                "{speechResult.transcript}"
              </p>
              <div style={{ borderTop: '1px solid var(--border)', paddingTop: '0.8rem' }}>
                <p style={{ fontSize: '0.88rem', color: '#475569', margin: 0 }}>
                  <b>Pacing Feedback:</b> {speechResult.pace_feedback}
                </p>
              </div>

              {Object.keys(speechResult.detected_fillers).length > 0 && (
                <div style={{ marginTop: '0.8rem' }}>
                  <span style={{ fontSize: '0.85rem', fontWeight: 700, display: 'block', marginBottom: '0.3rem' }}>Detected Fillers:</span>
                  <div style={{ display: 'flex', gap: '0.4rem', flexWrap: 'wrap' }}>
                    {Object.entries(speechResult.detected_fillers).map(([fw, count]) => (
                      <span key={fw} className="badge badge-red">'{fw}': {count}x</span>
                    ))}
                  </div>
                </div>
              )}
            </div>

            <div className="card" style={{ borderLeft: '4px solid #2563eb' }}>
              <h4 style={{ color: '#1e40af', fontSize: '1.05rem', fontWeight: 700, marginBottom: '0.6rem' }}>
                🎯 Vocal Delivery Tips
              </h4>
              <ul style={{ paddingLeft: '1.2rem', color: '#334155', fontSize: '0.9rem', lineHeight: 1.6 }}>
                {speechResult.feedback_tips.map((tip, i) => <li key={i}>{tip}</li>)}
              </ul>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}


// ==============================================================================
// 4. AI MOCK INTERVIEW TAB (Synced with User Profile Role)
// ==============================================================================
function InterviewTab({ apiStatus, userProfile, onSessionFinished, onOpenFaceInterview }) {
  const [stage, setStage] = useState('setup');
  const [role, setRole] = useState(userProfile.target_role || 'Software Engineer');
  const [difficulty, setDifficulty] = useState('Intermediate');
  const [questions, setQuestions] = useState([]);
  const [currentQIndex, setCurrentQIndex] = useState(0);
  const [answers, setAnswers] = useState([]);
  const [currentAnswer, setCurrentAnswer] = useState('');
  const [evaluating, setEvaluating] = useState(false);
  const [currentEval, setCurrentEval] = useState(null);
  const [sessionSummary, setSessionSummary] = useState(null);
  const [errorMsg, setErrorMsg] = useState(null);

  // Sync role with profile if changed
  useEffect(() => {
    if (userProfile.target_role) {
      setRole(userProfile.target_role);
    }
  }, [userProfile.target_role]);

  const handleStart = async () => {
    setErrorMsg(null);
    setEvaluating(true);
    try {
      const res = await fetch(`${API_BASE}/interview/start`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ job_role: role, difficulty, count: 5 })
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || 'Failed to start interview.');
      setQuestions(data.questions);
      setCurrentQIndex(0);
      setAnswers([]);
      setCurrentAnswer('');
      setCurrentEval(null);
      setStage('question');
    } catch (e) {
      setErrorMsg(e.message);
    } finally {
      setEvaluating(false);
    }
  };

  const handleSubmitAnswer = async () => {
    if (!currentAnswer.trim() || currentAnswer.trim().length < 8) {
      setErrorMsg('Please enter a substantive answer before submitting.');
      return;
    }
    setErrorMsg(null);
    setEvaluating(true);
    const qObj = questions[currentQIndex];

    try {
      const res = await fetch(`${API_BASE}/interview/evaluate-answer`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          question: qObj.question,
          user_answer: currentAnswer,
          job_role: role,
          difficulty
        })
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || 'Failed to evaluate answer.');
      setCurrentEval(data);

      const record = {
        question_text: qObj.question,
        difficulty,
        user_answer: currentAnswer,
        relevance_score: data.relevance_score,
        technical_correctness: data.technical_correctness,
        structure_rating: data.structure_rating,
        communication_quality: data.communication_quality,
        strengths: data.strengths,
        missing_points: data.missing_points,
        suggestions: data.suggestions,
        sample_answer: data.sample_answer
      };
      setAnswers(prev => [...prev, record]);
    } catch (e) {
      setErrorMsg(e.message);
    } finally {
      setEvaluating(false);
    }
  };

  const handleNext = async () => {
    if (currentQIndex + 1 < questions.length) {
      setCurrentQIndex(idx => idx + 1);
      setCurrentAnswer('');
      setCurrentEval(null);
    } else {
      setEvaluating(true);
      try {
        const res = await fetch(`${API_BASE}/interview/finish`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ job_role: role, difficulty, answers })
        });
        const data = await res.json();
        setSessionSummary(data);
        setStage('summary');
        if (onSessionFinished) onSessionFinished();
      } catch (e) {
        setErrorMsg('Error finalizing session.');
      } finally {
        setEvaluating(false);
      }
    }
  };

  return (
    <div className="animate-fade-in">
      <div style={{ marginBottom: '1.8rem' }}>
        <h2 style={{ fontSize: '1.8rem', fontWeight: 800 }}>AI Mock Interview Session</h2>
        <p style={{ color: 'var(--text-muted)' }}>
          Practice 5 role-specific questions tailored to your profile (<b>{userProfile.target_role}</b>). Evaluated with technical accuracy scoring, STAR structure ratings, and ideal model answers.
        </p>
      </div>

      {errorMsg && (
        <div style={{ backgroundColor: '#fef2f2', border: '1px solid #fecaca', borderRadius: '12px', padding: '1rem', color: '#b91c1c', marginBottom: '1.5rem', display: 'flex', alignItems: 'center', gap: '0.6rem' }}>
          <AlertTriangle size={20} />
          <span>{errorMsg}</span>
        </div>
      )}

      {/* 1. SETUP STAGE */}
      {stage === 'setup' && (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '1.2rem' }}>
          {onOpenFaceInterview && (
            <div
              className="card"
              style={{
                borderLeft: '6px solid #7c3aed',
                background: 'linear-gradient(135deg, #ffffff 0%, #eff6ff 100%)',
                display: 'flex',
                justifyContent: 'space-between',
                alignItems: 'center',
                gap: '1rem',
                flexWrap: 'wrap'
              }}
            >
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.85rem' }}>
                <div style={{ backgroundColor: '#eff6ff', color: '#2563eb', padding: '0.65rem', borderRadius: '10px' }}>
                  <Video size={22} />
                </div>
                <div>
                  <div style={{ fontWeight: 800, fontSize: '1rem', color: '#0f172a' }}>
                    Want live Camera, Eye Movement & Speaking Tone feedback?
                  </div>
                  <div style={{ fontSize: '0.85rem', color: '#475569' }}>
                    Try the 5-question <b>AI Face Interview Studio</b> powered by your resume, webcam, and voice DSP.
                  </div>
                </div>
              </div>
              <button className="btn btn-primary" onClick={onOpenFaceInterview}>
                Open AI Face Interview <ArrowRight size={15} />
              </button>
            </div>
          )}

        <div className="card">
          <h3 style={{ fontSize: '1.25rem', fontWeight: 700, marginBottom: '1rem' }}>Configure Mock Interview</h3>
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1.5rem', marginBottom: '1.5rem' }}>
            <div>
              <label style={{ display: 'block', fontSize: '0.85rem', fontWeight: 700, marginBottom: '0.4rem' }}>
                Job Role (Defaulted to Profile):
              </label>
              <select value={role} onChange={e => setRole(e.target.value)}>
                {[
                  'Software Engineer',
                  'Frontend Developer',
                  'Backend Developer',
                  'Full-Stack Developer',
                  'Data Scientist',
                  'Data Analyst',
                  'Machine Learning Engineer',
                  'Cyber Security Analyst',
                  'Cloud / DevOps Engineer',
                  'Product Manager'
                ].map(r => <option key={r} value={r}>{r}</option>)}
              </select>
            </div>

            <div>
              <label style={{ display: 'block', fontSize: '0.85rem', fontWeight: 700, marginBottom: '0.4rem' }}>
                Interview Difficulty:
              </label>
              <select value={difficulty} onChange={e => setDifficulty(e.target.value)}>
                <option value="Beginner">Beginner (Foundations & Definitions)</option>
                <option value="Intermediate">Intermediate (Architecture & Trade-offs)</option>
                <option value="Advanced">Advanced (Distributed Systems & Scalability)</option>
              </select>
            </div>
          </div>

          <button
            className="btn btn-primary"
            style={{ width: '100%', padding: '0.8rem' }}
            disabled={evaluating}
            onClick={handleStart}
          >
            {evaluating ? 'Generating 5 Questions with Gemini AI...' : '🚀 Start 5-Question Interview'}
          </button>
        </div>
        </div>
      )}

      {/* 2. QUESTION STAGE */}
      {stage === 'question' && questions[currentQIndex] && (
        <div className="animate-fade-in" style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
          {/* Progress Header */}
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <span style={{ fontSize: '0.95rem', fontWeight: 800, color: 'var(--primary)' }}>
              QUESTION {currentQIndex + 1} OF {questions.length}
            </span>
            <div style={{ display: 'flex', gap: '0.5rem' }}>
              <span className="badge badge-blue">{role}</span>
              <span className="badge badge-purple">{difficulty} Tier</span>
            </div>
          </div>

          {/* Progress Bar */}
          <div style={{ width: '100%', height: '7px', backgroundColor: '#e2e8f0', borderRadius: '4px', overflow: 'hidden' }}>
            <div style={{
              width: `${((currentQIndex + 1) / questions.length) * 100}%`,
              height: '100%',
              backgroundColor: 'var(--primary)',
              transition: 'width 0.3s ease'
            }} />
          </div>

          {/* Question Box */}
          <div className="card" style={{ borderLeft: '6px solid var(--primary)', backgroundColor: '#ffffff' }}>
            <span style={{ fontSize: '0.78rem', fontWeight: 700, color: 'var(--text-muted)', textTransform: 'uppercase' }}>
              Category: {questions[currentQIndex].category || 'Technical'}
            </span>
            <h3 style={{ fontSize: '1.3rem', fontWeight: 700, color: '#0f172a', margin: '0.4rem 0 0.8rem 0', lineHeight: 1.4 }}>
              {questions[currentQIndex].question}
            </h3>
            <p style={{ fontSize: '0.85rem', color: '#64748b', margin: 0 }}>
              <b>Evaluation Focus:</b> {questions[currentQIndex].key_focus}
            </p>
          </div>

          {/* Answer Area */}
          <div className="card">
            <label style={{ display: 'block', fontSize: '0.9rem', fontWeight: 700, marginBottom: '0.5rem' }}>
              Your Response:
            </label>
            <textarea
              rows={5}
              placeholder="Structure your answer clearly: state the core concept, provide a project example, and explain the trade-offs or outcome..."
              value={currentAnswer}
              onChange={e => setCurrentAnswer(e.target.value)}
              disabled={currentEval !== null}
            />

            {!currentEval && (
              <button
                className="btn btn-primary"
                style={{ marginTop: '1rem', width: '100%' }}
                disabled={evaluating || !currentAnswer.trim()}
                onClick={handleSubmitAnswer}
              >
                {evaluating ? 'Evaluating Answer with AI...' : '✨ Submit Answer for AI Scoring'}
              </button>
            )}
          </div>

          {/* Immediate Question Evaluation */}
          {currentEval && (
            <div className="card animate-fade-in" style={{ backgroundColor: '#ffffff' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem' }}>
                <h4 style={{ fontSize: '1.1rem', fontWeight: 700 }}>AI Evaluation Report</h4>
                <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                  <span style={{ fontSize: '0.85rem', fontWeight: 700 }}>Score:</span>
                  <span style={{
                    fontSize: '1.4rem',
                    fontWeight: 800,
                    color: currentEval.relevance_score >= 8.0 ? '#10b981' : (currentEval.relevance_score >= 6.0 ? '#2563eb' : '#ef4444')
                  }}>
                    {currentEval.relevance_score} <span style={{ fontSize: '0.9rem', color: '#94a3b8' }}>/ 10</span>
                  </span>
                </div>
              </div>

              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem', fontSize: '0.9rem', marginBottom: '1.2rem' }}>
                <div style={{ backgroundColor: '#f8fafc', padding: '0.8rem', borderRadius: '10px' }}>
                  <b>Technical Accuracy:</b> {currentEval.technical_correctness}
                </div>
                <div style={{ backgroundColor: '#f8fafc', padding: '0.8rem', borderRadius: '10px' }}>
                  <b>Structure & STAR:</b> {currentEval.structure_rating}
                </div>
              </div>

              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem', marginBottom: '1.2rem' }}>
                <div style={{ color: '#047857' }}>
                  <b>✨ Strengths:</b> {currentEval.strengths}
                </div>
                <div style={{ color: '#b45309' }}>
                  <b>⚠️ Missing Points:</b> {currentEval.missing_points}
                </div>
              </div>

              {/* Model Sample Answer */}
              <div style={{ backgroundColor: '#f5f3ff', border: '1px solid #ddd6fe', borderRadius: '10px', padding: '1rem', marginBottom: '1.2rem' }}>
                <h5 style={{ color: '#6d28d9', fontSize: '0.9rem', fontWeight: 700, margin: '0 0 0.4rem 0' }}>
                  🌟 Polished Model Sample Answer:
                </h5>
                <p style={{ color: '#4c1d95', fontSize: '0.9rem', margin: 0, lineHeight: 1.6 }}>
                  {currentEval.sample_answer}
                </p>
              </div>

              <button className="btn btn-primary" style={{ width: '100%' }} onClick={handleNext}>
                {currentQIndex + 1 < questions.length ? (
                  <>Next: Question {currentQIndex + 2} <ArrowRight size={17} /></>
                ) : (
                  <>🏁 Finish Interview & Generate Full Report</>
                )}
              </button>
            </div>
          )}
        </div>
      )}

      {/* 3. SUMMARY STAGE */}
      {stage === 'summary' && sessionSummary && (
        <div className="animate-fade-in" style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
          <div style={{
            background: 'linear-gradient(135deg, #2563eb, #7c3aed)',
            color: 'white',
            padding: '2.5rem',
            borderRadius: '20px',
            textAlign: 'center'
          }}>
            <h2 style={{ color: 'white', fontSize: '2.2rem', fontWeight: 800 }}>🎉 Mock Interview Completed!</h2>
            <p style={{ color: '#e2e8f0', fontSize: '1rem', marginTop: '0.4rem' }}>
              Candidate: <b>{userProfile.name}</b> • Role: <b>{sessionSummary.job_role}</b> ({sessionSummary.difficulty} Tier)
            </p>
            <div style={{ fontSize: '3.6rem', fontWeight: 800, margin: '1rem 0' }}>
              {sessionSummary.average_score} <span style={{ fontSize: '1.5rem', color: '#e2e8f0' }}>/ 10</span>
            </div>
            <p style={{ fontSize: '0.85rem', color: '#cbd5e1' }}>Saved to SQLite Database (Session #{sessionSummary.session_id})</p>
          </div>

          <div className="card">
            <h4 style={{ fontSize: '1.15rem', fontWeight: 700, marginBottom: '0.6rem' }}>Executive Performance Synthesis</h4>
            <p style={{ color: '#334155', lineHeight: 1.6, margin: 0 }}>
              {sessionSummary.performance_summary}
            </p>
          </div>

          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1.2rem' }}>
            <div className="card" style={{ borderLeft: '4px solid #10b981' }}>
              <h4 style={{ color: '#065f46', fontSize: '1.05rem', fontWeight: 700, marginBottom: '0.6rem' }}>
                🌟 Top Demonstrated Strengths
              </h4>
              <ul style={{ paddingLeft: '1.2rem', color: '#334155', fontSize: '0.9rem', lineHeight: 1.6 }}>
                {sessionSummary.strengths.map((s, i) => <li key={i}>{s}</li>)}
              </ul>
            </div>

            <div className="card" style={{ borderLeft: '4px solid #ef4444' }}>
              <h4 style={{ color: '#991b1b', fontSize: '1.05rem', fontWeight: 700, marginBottom: '0.6rem' }}>
                ⚠️ Gaps to Target
              </h4>
              <ul style={{ paddingLeft: '1.2rem', color: '#334155', fontSize: '0.9rem', lineHeight: 1.6 }}>
                {sessionSummary.weaknesses.map((w, i) => <li key={i}>{w}</li>)}
              </ul>
            </div>
          </div>

          <div className="card">
            <h4 style={{ fontSize: '1.15rem', fontWeight: 700, marginBottom: '0.8rem' }}>📅 Personalized 4-Week Study Roadmap</h4>
            <ol style={{ paddingLeft: '1.3rem', color: '#1e293b', fontSize: '0.92rem', lineHeight: 1.8 }}>
              {sessionSummary.improvement_plan.map((step, i) => (
                <li key={i}><b>{step}</b></li>
              ))}
            </ol>
          </div>

          <button className="btn btn-primary" onClick={() => setStage('setup')}>
            <RotateCcw size={17} /> Take Another Mock Interview
          </button>
        </div>
      )}
    </div>
  );
}


// ==============================================================================
// 5. CAREER READINESS TAB
// ==============================================================================
function ReadinessTab({ userProfile }) {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetch(`${API_BASE}/readiness`)
      .then(r => r.json())
      .then(res => {
        setData(res);
        setLoading(false);
      })
      .catch(() => setLoading(false));
  }, []);

  if (loading) return <div>Loading career readiness profile...</div>;

  if (data?.status === 'empty') {
    return (
      <div className="card animate-fade-in" style={{ textAlign: 'center', padding: '3rem 1.5rem' }}>
        <Target size={48} color="#2563eb" style={{ margin: '0 auto 1rem auto' }} />
        <h3 style={{ fontSize: '1.3rem', fontWeight: 700, marginBottom: '0.5rem' }}>No Assessment Data Yet for {userProfile?.name}</h3>
        <p style={{ color: 'var(--text-muted)', maxWidth: '480px', margin: '0 auto' }}>
          Complete at least one activity (Resume Analysis, Speech Evaluation, or Mock Interview) to generate your synthesized career readiness score.
        </p>
      </div>
    );
  }

  return (
    <div className="animate-fade-in" style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
      <div>
        <h2 style={{ fontSize: '1.8rem', fontWeight: 800 }}>Centralized Career Readiness Engine</h2>
        <p style={{ color: 'var(--text-muted)' }}>
          Combines Resume Readiness (30%), Speech Quality (30%), and Mock Interview Performance (40%) into a unified career readiness index for <b>{userProfile?.name}</b>.
        </p>
      </div>

      <div className="card" style={{ display: 'grid', gridTemplateColumns: '260px 1fr', gap: '2rem', alignItems: 'center' }}>
        <div style={{ textAlign: 'center', borderRight: '1px solid var(--border)', paddingRight: '1.5rem' }}>
          <span style={{ fontSize: '0.85rem', fontWeight: 700, color: 'var(--text-muted)', textTransform: 'uppercase' }}>Career Readiness</span>
          <div style={{ fontSize: '3.6rem', fontWeight: 800, color: data.overall_score >= 80 ? '#10b981' : '#2563eb', lineHeight: 1.1 }}>
            {data.overall_score}
            <span style={{ fontSize: '1.3rem', color: '#94a3b8' }}> / 100</span>
          </div>
          <span className="badge badge-green" style={{ marginTop: '0.5rem' }}>{data.readiness_tier}</span>
        </div>

        <div>
          <h4 style={{ fontSize: '1rem', fontWeight: 700, marginBottom: '0.6rem' }}>Contributing Component Weights:</h4>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.4rem', fontSize: '0.9rem', color: '#334155' }}>
            <div>
              {data.components_used.resume.included ? (
                <>✓ <b>Resume Readiness:</b> {data.components_used.resume.score}/100 (Weight: {data.components_used.resume.weight_percent}%)</>
              ) : '— Resume Analysis not completed yet'}
            </div>
            <div>
              {data.components_used.speech.included ? (
                <>✓ <b>Speech Communication:</b> {data.components_used.speech.score}/100 (Weight: {data.components_used.speech.weight_percent}%)</>
              ) : '— Speech Evaluation not completed yet'}
            </div>
            <div>
              {data.components_used.interview.included ? (
                <>✓ <b>Mock Interview Average:</b> {data.components_used.interview.score}/100 (Weight: {data.components_used.interview.weight_percent}%)</>
              ) : '— Mock Interviews not completed yet'}
            </div>
          </div>
        </div>
      </div>

      <div className="card">
        <h4 style={{ color: '#1e40af', fontSize: '1.1rem', fontWeight: 700, marginBottom: '0.6rem' }}>Executive Readiness Summary</h4>
        <p style={{ color: '#334155', lineHeight: 1.6, margin: 0 }}>{data.summary}</p>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1.5rem' }}>
        <div className="card" style={{ borderLeft: '4px solid #ef4444' }}>
          <h4 style={{ color: '#991b1b', fontSize: '1.05rem', fontWeight: 700, marginBottom: '0.6rem' }}>
            🛠️ Priority Technical Skill Gaps
          </h4>
          <ul style={{ paddingLeft: '1.2rem', color: '#334155', fontSize: '0.9rem', lineHeight: 1.6 }}>
            {data.technical_gaps.map((tg, i) => <li key={i}>{tg}</li>)}
          </ul>
        </div>

        <div className="card" style={{ borderLeft: '4px solid #f59e0b' }}>
          <h4 style={{ color: '#92400e', fontSize: '1.05rem', fontWeight: 700, marginBottom: '0.6rem' }}>
            🎙️ Vocal Polish & Pacing Areas
          </h4>
          <ul style={{ paddingLeft: '1.2rem', color: '#334155', fontSize: '0.9rem', lineHeight: 1.6 }}>
            {data.communication_gaps.length > 0 ? (
              data.communication_gaps.map((cg, i) => <li key={i}>{cg}</li>)
            ) : (
              <li>Crisp delivery with minimal hesitation.</li>
            )}
          </ul>
        </div>
      </div>

      <div className="card">
        <h4 style={{ fontSize: '1.1rem', fontWeight: 700, marginBottom: '0.6rem' }}>🎯 Recommended Next Steps</h4>
        <ol style={{ paddingLeft: '1.3rem', color: '#1e293b', fontSize: '0.92rem', lineHeight: 1.8 }}>
          {data.action_plan.map((act, i) => <li key={i}>{act}</li>)}
        </ol>
      </div>
    </div>
  );
}


// ==============================================================================
// 6. PROGRESS DASHBOARD TAB
// ==============================================================================
function ProgressTab({ stats, onReset }) {
  const [history, setHistory] = useState({ sessions: [], resumes: [], speeches: [] });
  const [loading, setLoading] = useState(true);

  const fetchHistory = async () => {
    try {
      const res = await fetch(`${API_BASE}/history`);
      const data = await res.json();
      setHistory(data);
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchHistory();
  }, []);

  const handleClearHistory = async () => {
    if (window.confirm('Are you sure you want to reset all history? This will permanently delete records from SQLite.')) {
      await fetch(`${API_BASE}/history/clear`, { method: 'POST' });
      fetchHistory();
      if (onReset) onReset();
    }
  };

  return (
    <div className="animate-fade-in" style={{ display: 'flex', flexDirection: 'column', gap: '1.8rem' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <div>
          <h2 style={{ fontSize: '1.8rem', fontWeight: 800 }}>Performance Analytics Dashboard</h2>
          <p style={{ color: 'var(--text-muted)' }}>Historical mock interview records and score improvement trends from SQLite.</p>
        </div>
        <button className="btn btn-danger" onClick={handleClearHistory}>
          <Trash2 size={16} /> Reset History
        </button>
      </div>

      {/* KPI Cards */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(5, 1fr)', gap: '1rem' }}>
        <div className="card" style={{ textAlign: 'center' }}>
          <span style={{ fontSize: '0.8rem', fontWeight: 700, color: 'var(--text-muted)' }}>Total Sessions</span>
          <div style={{ fontSize: '2rem', fontWeight: 800, color: 'var(--primary)' }}>{stats.total_interviews}</div>
        </div>
        <div className="card" style={{ textAlign: 'center' }}>
          <span style={{ fontSize: '0.8rem', fontWeight: 700, color: 'var(--text-muted)' }}>Average Score</span>
          <div style={{ fontSize: '2rem', fontWeight: 800, color: '#10b981' }}>{stats.average_interview_score || '—'}</div>
        </div>
        <div className="card" style={{ textAlign: 'center' }}>
          <span style={{ fontSize: '0.8rem', fontWeight: 700, color: 'var(--text-muted)' }}>Peak Score</span>
          <div style={{ fontSize: '2rem', fontWeight: 800, color: '#059669' }}>{stats.highest_interview_score || '—'}</div>
        </div>
        <div className="card" style={{ textAlign: 'center' }}>
          <span style={{ fontSize: '0.8rem', fontWeight: 700, color: 'var(--text-muted)' }}>Resume Score</span>
          <div style={{ fontSize: '2rem', fontWeight: 800, color: '#7c3aed' }}>{stats.latest_resume_score || '—'}</div>
        </div>
        <div className="card" style={{ textAlign: 'center' }}>
          <span style={{ fontSize: '0.8rem', fontWeight: 700, color: 'var(--text-muted)' }}>Speech Score</span>
          <div style={{ fontSize: '2rem', fontWeight: 800, color: '#2563eb' }}>{stats.latest_speech_score || '—'}</div>
        </div>
      </div>

      {/* Interactive SVG Trend Chart */}
      {history.sessions.length > 0 && (
        <div className="card">
          <h4 style={{ fontSize: '1.1rem', fontWeight: 700, marginBottom: '1rem' }}>
            📈 Interview Score Improvement Trajectory
          </h4>
          <div style={{ width: '100%', height: '220px', position: 'relative' }}>
            <svg viewBox="0 0 800 200" style={{ width: '100%', height: '100%', overflow: 'visible' }}>
              <line x1="50" y1="40" x2="780" y2="40" stroke="#10b981" strokeWidth="2" strokeDasharray="4 4" />
              <text x="785" y="45" fill="#10b981" fontSize="12" fontWeight="700">Target (8.0)</text>

              {history.sessions.map((s, idx) => {
                const total = history.sessions.length;
                const x = 80 + (idx * ((720) / Math.max(1, total - 1)));
                const y = 180 - (s.average_score / 10) * 160;

                const prev = idx > 0 ? history.sessions[idx - 1] : null;
                const prevX = prev ? 80 + ((idx - 1) * (720 / Math.max(1, total - 1))) : x;
                const prevY = prev ? 180 - (prev.average_score / 10) * 160 : y;

                return (
                  <g key={s.id}>
                    {idx > 0 && (
                      <line x1={prevX} y1={prevY} x2={x} y2={y} stroke="#2563eb" strokeWidth="3" />
                    )}
                    <circle cx={x} cy={y} r="6" fill="#7c3aed" stroke="white" strokeWidth="2" />
                    <text x={x} y={y - 12} fill="#1e293b" fontSize="12" fontWeight="700" textAnchor="middle">
                      {s.average_score}/10
                    </text>
                    <text x={x} y="195" fill="#64748b" fontSize="11" textAnchor="middle">
                      #{s.id} {s.job_role.split(' ')[0]}
                    </text>
                  </g>
                );
              })}
            </svg>
          </div>
        </div>
      )}

      {/* Historical Sessions List */}
      {history.sessions.length > 0 ? (
        <div className="card">
          <h4 style={{ fontSize: '1.1rem', fontWeight: 700, marginBottom: '1rem' }}>Past Mock Interview Records</h4>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.8rem' }}>
            {history.sessions.map(s => (
              <div key={s.id} style={{ border: '1px solid var(--border)', borderRadius: '12px', padding: '1rem', backgroundColor: '#fafafa' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                  <div>
                    <span style={{ fontWeight: 700, color: '#0f172a' }}>
                      Session #{s.id}: {s.job_role} ({s.difficulty} Tier)
                    </span>
                    <span style={{ fontSize: '0.8rem', color: '#64748b', marginLeft: '0.75rem' }}>{s.timestamp}</span>
                  </div>
                  <span style={{ fontWeight: 800, fontSize: '1.1rem', color: s.average_score >= 8.0 ? '#10b981' : '#2563eb' }}>
                    {s.average_score} / 10
                  </span>
                </div>
                <p style={{ fontSize: '0.88rem', color: '#475569', margin: '0.4rem 0 0 0' }}>
                  {s.performance_summary}
                </p>
              </div>
            ))}
          </div>
        </div>
      ) : (
        <div className="card" style={{ textAlign: 'center', padding: '2.5rem' }}>
          <p style={{ color: 'var(--text-muted)', margin: 0 }}>No past mock interviews found. Take a session to populate records!</p>
        </div>
      )}
    </div>
  );
}
