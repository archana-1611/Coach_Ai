import React, { useState, useEffect, useRef } from 'react';
import {
  Video,
  VideoOff,
  Mic,
  MicOff,
  Eye,
  Volume2,
  VolumeX,
  Play,
  Square,
  RotateCcw,
  CheckCircle2,
  AlertTriangle,
  Sparkles,
  Upload,
  FileCheck,
  Award,
  ThumbsUp,
  ThumbsDown,
  TrendingUp,
  ArrowRight,
  ChevronDown,
  ChevronUp,
  Clock,
  User,
  Briefcase,
  Activity
} from 'lucide-react';
import { WavAudioRecorder } from '../utils/audioRecorder';

const API_BASE = '/api';

const PRESET_ROLES = [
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
];

export default function FaceInterviewTab({ apiStatus, userProfile, onSessionFinished }) {
  // Stage: 'setup' | 'interview' | 'report'
  const [stage, setStage] = useState('setup');

  // Setup state
  const [candidateName, setCandidateName] = useState(userProfile?.name || 'Alex Rivera');
  const [selectedRole, setSelectedRole] = useState(
    PRESET_ROLES.includes(userProfile?.target_role) ? userProfile.target_role : 'Software Engineer'
  );
  const [customRole, setCustomRole] = useState('');
  const [difficulty, setDifficulty] = useState('Intermediate');
  const [resumeMode, setResumeMode] = useState(userProfile?.resume_text ? 'profile' : 'upload');
  const [uploadedFile, setUploadedFile] = useState(null);

  // Interview session state
  const [questions, setQuestions] = useState([]);
  const [activeResumeName, setActiveResumeName] = useState('');
  const [activeResumeText, setActiveResumeText] = useState('');
  const [currentQIndex, setCurrentQIndex] = useState(0);
  const [answeredRecords, setAnsweredRecords] = useState([]);
  const [currentQuestionResult, setCurrentQuestionResult] = useState(null);
  const [finalReport, setFinalReport] = useState(null);
  const [historyList, setHistoryList] = useState([]);
  const [selectedHistorySession, setSelectedHistorySession] = useState(null);

  // Hardware & Recording state
  const [cameraReady, setCameraReady] = useState(false);
  const [hardwareError, setHardwareError] = useState(null);
  const [isRecording, setIsRecording] = useState(false);
  const [recordingSec, setRecordingSec] = useState(0);
  const [volumeLevel, setVolumeLevel] = useState(0);
  const [liveTranscript, setLiveTranscript] = useState('');
  const [manualFallbackText, setManualFallbackText] = useState('');
  const [liveTelemetry, setLiveTelemetry] = useState({
    face_detected: false,
    face_count: 0,
    multiple_faces_detected: false,
    face_boxes: [],
    eye_contact: false,
    gaze_direction: 'Initializing...',
    face_centered: false,
    lighting: 'Good'
  });
  const [voiceReaderEnabled, setVoiceReaderEnabled] = useState(true);

  // Loading & errors
  const [loading, setLoading] = useState(false);
  const [loadingLabel, setLoadingLabel] = useState('');
  const [errorMsg, setErrorMsg] = useState(null);

  // Refs for media streams, timers, and frame metrics
  const videoRef = useRef(null);
  const canvasRef = useRef(null);
  const streamRef = useRef(null);
  const wavRecorderRef = useRef(null);
  const speechRecRef = useRef(null);
  const timerIntervalRef = useRef(null);
  const frameIntervalRef = useRef(null);
  const volumeIntervalRef = useRef(null);
  const questionFramesRef = useRef([]);
  const allSessionFramesRef = useRef([]);
  const liveTranscriptRef = useRef('');
  const isRecordingRef = useRef(false);

  useEffect(() => {
    isRecordingRef.current = isRecording;
  }, [isRecording]);

  // Sync defaults with userProfile updates
  useEffect(() => {
    if (userProfile?.name) setCandidateName(userProfile.name);
    if (userProfile?.target_role && PRESET_ROLES.includes(userProfile.target_role)) {
      setSelectedRole(userProfile.target_role);
    }
  }, [userProfile]);

  // Fetch past face interview history on mount
  const fetchHistory = async () => {
    try {
      const res = await fetch(`${API_BASE}/face-interview/history`);
      if (res.ok) {
        const data = await res.json();
        setHistoryList(data);
      }
    } catch (e) {
      console.error('Failed to fetch face interview history:', e);
    }
  };

  useEffect(() => {
    fetchHistory();
    return () => {
      stopAllHardware();
    };
  }, []);

  // Re-attach video stream when entering interview view
  useEffect(() => {
    if (stage === 'interview' && videoRef.current && streamRef.current) {
      videoRef.current.srcObject = streamRef.current;
    }
  }, [stage]);

  // Speak question aloud if voiceReaderEnabled
  useEffect(() => {
    if (stage === 'interview' && voiceReaderEnabled && questions[currentQIndex] && !currentQuestionResult) {
      speakText(questions[currentQIndex].question);
    }
    return () => {
      if (window.speechSynthesis) window.speechSynthesis.cancel();
    };
  }, [stage, currentQIndex, voiceReaderEnabled, questions]);

  const speakText = (text) => {
    if (!window.speechSynthesis || !text) return;
    window.speechSynthesis.cancel();
    const utter = new SpeechSynthesisUtterance(text);
    utter.rate = 1.0;
    utter.pitch = 1.0;
    window.speechSynthesis.speak(utter);
  };

  const stopAllHardware = () => {
    if (timerIntervalRef.current) clearInterval(timerIntervalRef.current);
    if (frameIntervalRef.current) clearInterval(frameIntervalRef.current);
    if (volumeIntervalRef.current) clearInterval(volumeIntervalRef.current);
    if (speechRecRef.current) {
      try { speechRecRef.current.stop(); } catch (_) {}
      speechRecRef.current = null;
    }
    if (wavRecorderRef.current && wavRecorderRef.current.isRecording) {
      wavRecorderRef.current.stop().catch(() => {});
    }
    if (streamRef.current) {
      streamRef.current.getTracks().forEach(t => t.stop());
      streamRef.current = null;
    }
    if (window.speechSynthesis) {
      window.speechSynthesis.cancel();
    }
    setCameraReady(false);
    setIsRecording(false);
  };

  const initCameraAndMic = async () => {
    setHardwareError(null);
    try {
      const stream = await navigator.mediaDevices.getUserMedia({
        video: { width: { ideal: 640 }, height: { ideal: 480 }, facingMode: 'user' },
        audio: { echoCancellation: true, noiseSuppression: true }
      });
      streamRef.current = stream;
      if (videoRef.current) {
        videoRef.current.srcObject = stream;
      }
      setCameraReady(true);
      return true;
    } catch (err) {
      setCameraReady(false);
      setHardwareError(
        'Camera or Microphone permission was denied or no device was detected. Please allow webcam & mic access in your browser, or use the text fallback below.'
      );
      return false;
    }
  };

  // Continuous real-time face & multi-face detection while camera is live in interview studio
  useEffect(() => {
    if (stage !== 'interview' || !cameraReady) {
      if (frameIntervalRef.current) {
        clearInterval(frameIntervalRef.current);
        frameIntervalRef.current = null;
      }
      return;
    }

    const runCheck = () => {
      captureAndAnalyzeFrame();
    };
    const initTimeout = setTimeout(runCheck, 450);
    frameIntervalRef.current = setInterval(runCheck, 1100);

    return () => {
      clearTimeout(initTimeout);
      if (frameIntervalRef.current) {
        clearInterval(frameIntervalRef.current);
        frameIntervalRef.current = null;
      }
    };
  }, [stage, cameraReady]);

  const captureAndAnalyzeFrame = async () => {
    if (!videoRef.current || !canvasRef.current || !cameraReady || !streamRef.current) return;
    const video = videoRef.current;
    if (video.readyState < 2) return;

    const canvas = canvasRef.current;
    canvas.width = 320;
    canvas.height = 240;
    const ctx = canvas.getContext('2d');
    ctx.drawImage(video, 0, 0, canvas.width, canvas.height);

    canvas.toBlob(async (blob) => {
      if (!blob) return;
      const fd = new FormData();
      fd.append('file', blob, 'frame.jpg');
      try {
        const res = await fetch(`${API_BASE}/face-interview/analyze-frame`, {
          method: 'POST',
          body: fd
        });
        if (res.ok) {
          const telemetry = await res.json();
          setLiveTelemetry(telemetry);
          if (telemetry.valid && isRecordingRef.current) {
            questionFramesRef.current.push(telemetry);
            allSessionFramesRef.current.push(telemetry);
          }
        }
      } catch (_) {
        // Silent ignore transient frame upload errors
      }
    }, 'image/jpeg', 0.72);
  };

  const effectiveRole = customRole.trim() ? customRole.trim() : selectedRole;

  // STEP 1: Start Face Interview
  const handleStartFaceInterview = async () => {
    setErrorMsg(null);
    if (!candidateName.trim()) {
      setErrorMsg('Please enter the candidate name.');
      return;
    }
    if (resumeMode === 'upload' && !uploadedFile) {
      setErrorMsg('Please upload a PDF or DOCX resume, or choose your attached profile resume.');
      return;
    }

    setLoading(true);
    setLoadingLabel('Analyzing resume context & generating 5 personalized interview questions...');

    const formData = new FormData();
    formData.append('candidate_name', candidateName.trim());
    formData.append('job_role', effectiveRole);
    formData.append('difficulty', difficulty);
    formData.append('use_profile_resume', resumeMode === 'profile' ? 'true' : 'false');
    if (resumeMode === 'upload' && uploadedFile) {
      formData.append('file', uploadedFile);
    }

    try {
      const res = await fetch(`${API_BASE}/face-interview/start`, {
        method: 'POST',
        body: formData
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || 'Failed to generate AI Face Interview.');

      setQuestions(data.questions);
      setActiveResumeName(data.resume_file_name);
      setActiveResumeText(data.resume_text || '');
      setCurrentQIndex(0);
      setAnsweredRecords([]);
      setCurrentQuestionResult(null);
      setFinalReport(null);
      allSessionFramesRef.current = [];

      await initCameraAndMic();
      setStage('interview');
      if (onSessionFinished) onSessionFinished(); // refresh profile if new resume uploaded
    } catch (e) {
      setErrorMsg(e.message);
    } finally {
      setLoading(false);
      setLoadingLabel('');
    }
  };

  // STEP 2A: Start Recording Face + Eye + Audio Answer
  const startAnswering = async () => {
    setErrorMsg(null);
    if (window.speechSynthesis) window.speechSynthesis.cancel();

    let ready = cameraReady;
    if (!ready || !streamRef.current) {
      ready = await initCameraAndMic();
    }
    if (!ready || !streamRef.current) return;

    questionFramesRef.current = [];
    liveTranscriptRef.current = '';
    setLiveTranscript('');
    setRecordingSec(0);

    // Start WAV Recorder
    const recorder = new WavAudioRecorder();
    recorder.start(streamRef.current);
    wavRecorderRef.current = recorder;

    // Start Web Speech API live captions if available
    const SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (SpeechRec) {
      try {
        const recognition = new SpeechRec();
        recognition.continuous = true;
        recognition.interimResults = true;
        recognition.lang = 'en-US';
        recognition.onresult = (event) => {
          let finalTxt = '';
          let interimTxt = '';
          for (let i = 0; i < event.results.length; i++) {
            const chunk = event.results[i][0].transcript;
            if (event.results[i].isFinal) finalTxt += chunk + ' ';
            else interimTxt += chunk;
          }
          const combined = (finalTxt + interimTxt).trim();
          liveTranscriptRef.current = combined;
          setLiveTranscript(combined);
        };
        recognition.onerror = () => {};
        recognition.start();
        speechRecRef.current = recognition;
      } catch (_) {}
    }

    setIsRecording(true);
    isRecordingRef.current = true;

    // Capture initial recorded frame immediately (continuous interval handles subsequent frames)
    captureAndAnalyzeFrame();

    // Timer & audio volume meter
    timerIntervalRef.current = setInterval(() => {
      setRecordingSec(prev => prev + 1);
    }, 1000);

    volumeIntervalRef.current = setInterval(() => {
      if (wavRecorderRef.current) {
        setVolumeLevel(wavRecorderRef.current.getVolumeLevel());
      }
    }, 100);
  };

  // STEP 2B: Stop Recording & Evaluate Answer
  const stopAndEvaluateAnswer = async (useFallbackText = false) => {
    setErrorMsg(null);
    clearInterval(timerIntervalRef.current);
    clearInterval(volumeIntervalRef.current);

    if (speechRecRef.current) {
      try { speechRecRef.current.stop(); } catch (_) {}
      speechRecRef.current = null;
    }

    let wavBlob = null;
    if (!useFallbackText && wavRecorderRef.current && wavRecorderRef.current.isRecording) {
      await captureAndAnalyzeFrame();
      wavBlob = await wavRecorderRef.current.stop();
    }
    setIsRecording(false);
    isRecordingRef.current = false;
    setVolumeLevel(0);

    const qObj = questions[currentQIndex];
    const spokenDuration = Math.max(2, recordingSec);
    const transcriptFallback = useFallbackText ? manualFallbackText.trim() : liveTranscriptRef.current.trim();

    if (useFallbackText && transcriptFallback.length < 8) {
      setErrorMsg('Please type a substantive answer before submitting.');
      return;
    }

    setLoading(true);
    setLoadingLabel('Analyzing face eye-contact, speaking tone & answer accuracy...');

    const formData = new FormData();
    formData.append('question', qObj.question);
    formData.append('category', qObj.category || 'Technical');
    formData.append('resume_anchor', qObj.resume_anchor || effectiveRole);
    formData.append('job_role', effectiveRole);
    formData.append('difficulty', difficulty);
    formData.append('candidate_name', candidateName);
    formData.append('resume_context', activeResumeText);
    formData.append('duration_sec', useFallbackText ? 25.0 : spokenDuration);
    formData.append('browser_transcript', transcriptFallback);
    formData.append('frame_metrics_json', JSON.stringify(questionFramesRef.current));
    if (wavBlob) {
      formData.append('audio_file', wavBlob, `q${currentQIndex + 1}_answer.wav`);
    }

    try {
      const res = await fetch(`${API_BASE}/face-interview/evaluate-answer`, {
        method: 'POST',
        body: formData
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || 'Failed to evaluate answer.');

      setCurrentQuestionResult(data);
      setManualFallbackText('');

      const flatRecord = {
        question_number: currentQIndex + 1,
        category: data.category,
        resume_anchor: data.resume_anchor,
        question_text: data.question_text,
        transcript: data.transcript,
        duration_sec: data.duration_sec,
        relevance_score: data.evaluation.relevance_score,
        technical_correctness: data.evaluation.technical_correctness,
        structure_rating: data.evaluation.structure_rating,
        communication_quality: data.evaluation.communication_quality,
        pros: data.evaluation.pros || [],
        cons: data.evaluation.cons || [],
        improvements: data.evaluation.improvements || '',
        sample_answer: data.evaluation.sample_answer || '',
        wpm: data.speech.wpm,
        filler_count: data.speech.filler_count,
        detected_fillers: data.speech.detected_fillers || {},
        tone_label: data.speech.tone_label,
        tone_score: data.speech.clarity_score,
        pitch_mean_hz: data.speech.pitch_mean_hz,
        pitch_std_hz: data.speech.pitch_std_hz,
        pause_ratio: data.speech.pause_ratio,
        eye_contact_pct: data.face.eye_contact_pct,
        head_stability_score: data.face.head_stability_score,
        eye_shifts: data.face.eye_movement_shifts,
        visual_score: data.face.visual_score,
        dominant_gaze: data.face.dominant_gaze,
        smile_composure_pct: data.face.smile_composure_pct
      };

      setAnsweredRecords(prev => [...prev, flatRecord]);
    } catch (e) {
      setErrorMsg(e.message);
    } finally {
      setLoading(false);
      setLoadingLabel('');
    }
  };

  // STEP 2C: Advance to Next Question or Finalize Report
  const handleNextOrFinish = async () => {
    setErrorMsg(null);
    if (currentQIndex + 1 < questions.length) {
      setCurrentQIndex(idx => idx + 1);
      setCurrentQuestionResult(null);
      setLiveTranscript('');
      setRecordingSec(0);
    } else {
      setLoading(true);
      setLoadingLabel('Synthesizing comprehensive Pros, Cons, Tone & Eye-Contact Report...');
      try {
        const res = await fetch(`${API_BASE}/face-interview/finish`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            candidate_name: candidateName,
            job_role: effectiveRole,
            difficulty,
            resume_file_name: activeResumeName,
            resume_text: activeResumeText,
            answers: answeredRecords,
            all_frame_metrics: allSessionFramesRef.current
          })
        });
        const data = await res.json();
        if (!res.ok) throw new Error(data.detail || 'Failed to finalize face interview report.');

        stopAllHardware();
        setFinalReport(data);
        setStage('report');
        fetchHistory();
        if (onSessionFinished) onSessionFinished();
      } catch (e) {
        setErrorMsg(e.message);
      } finally {
        setLoading(false);
        setLoadingLabel('');
      }
    }
  };

  const loadPastReport = async (session) => {
    setLoading(true);
    try {
      const res = await fetch(`${API_BASE}/face-interview/${session.id}/answers`);
      const ans = res.ok ? await res.json() : [];
      setFinalReport({ ...session, answers: ans });
      setStage('report');
    } catch (e) {
      setErrorMsg('Could not load historical face interview details.');
    } finally {
      setLoading(false);
    }
  };

  const resetToSetup = () => {
    stopAllHardware();
    setStage('setup');
    setQuestions([]);
    setAnsweredRecords([]);
    setCurrentQuestionResult(null);
    setFinalReport(null);
    setErrorMsg(null);
  };

  return (
    <div className="animate-fade-in">
      {/* HEADER */}
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '1.6rem', flexWrap: 'wrap', gap: '1rem' }}>
        <div>
          <div style={{ display: 'inline-flex', alignItems: 'center', gap: '0.45rem', background: '#eff6ff', color: '#2563eb', padding: '0.28rem 0.75rem', borderRadius: '9999px', fontSize: '0.78rem', fontWeight: 700, marginBottom: '0.5rem' }}>
            <Video size={14} /> Multimodal Camera + Voice + Resume Assessment
          </div>
          <h2 style={{ fontSize: '1.85rem', fontWeight: 800, margin: 0 }}>AI Face Interview Studio</h2>
          <p style={{ color: 'var(--text-muted)', marginTop: '0.25rem' }}>
            Personalized 5-question live video interview based on your name, target role, and uploaded resume — tracking eye contact, face movement, speaking tone, and full pros & cons.
          </p>
        </div>

        {stage !== 'setup' && (
          <button className="btn btn-secondary" onClick={resetToSetup}>
            <RotateCcw size={16} /> New Face Interview
          </button>
        )}
      </div>

      {errorMsg && (
        <div style={{ backgroundColor: '#fef2f2', border: '1px solid #fecaca', borderRadius: '12px', padding: '1rem', color: '#b91c1c', marginBottom: '1.4rem', display: 'flex', alignItems: 'center', gap: '0.6rem' }}>
          <AlertTriangle size={20} />
          <span>{errorMsg}</span>
        </div>
      )}

      {/* ===================================================================== */}
      {/* STAGE 1: SETUP (NAME, ROLE, DIFFICULTY, RESUME) */}
      {/* ===================================================================== */}
      {stage === 'setup' && (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '1.8rem' }}>
          <div className="card">
            <h3 style={{ fontSize: '1.25rem', fontWeight: 800, marginBottom: '1.2rem' }}>
              1. Candidate Profile, Role & Resume Setup
            </h3>

            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1.3rem', marginBottom: '1.3rem' }}>
              <div>
                <label style={{ display: 'block', fontSize: '0.85rem', fontWeight: 700, marginBottom: '0.4rem' }}>
                  Candidate Name:
                </label>
                <input
                  type="text"
                  value={candidateName}
                  onChange={e => setCandidateName(e.target.value)}
                  placeholder="Enter your full name"
                />
              </div>

              <div>
                <label style={{ display: 'block', fontSize: '0.85rem', fontWeight: 700, marginBottom: '0.4rem' }}>
                  Interview Difficulty Tier:
                </label>
                <select value={difficulty} onChange={e => setDifficulty(e.target.value)}>
                  <option value="Beginner">Beginner (Core Foundations & Resume Walkthrough)</option>
                  <option value="Intermediate">Intermediate (Project Depth, Trade-offs & Scenarios)</option>
                  <option value="Advanced">Advanced (Scalability, Architecture & Edge Cases)</option>
                </select>
              </div>
            </div>

            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1.3rem', marginBottom: '1.5rem' }}>
              <div>
                <label style={{ display: 'block', fontSize: '0.85rem', fontWeight: 700, marginBottom: '0.4rem' }}>
                  Target Job Role:
                </label>
                <select value={selectedRole} onChange={e => setSelectedRole(e.target.value)}>
                  {PRESET_ROLES.map(r => (
                    <option key={r} value={r}>{r}</option>
                  ))}
                </select>
              </div>

              <div>
                <label style={{ display: 'block', fontSize: '0.85rem', fontWeight: 700, marginBottom: '0.4rem' }}>
                  Or Enter Custom Job Role (optional):
                </label>
                <input
                  type="text"
                  value={customRole}
                  onChange={e => setCustomRole(e.target.value)}
                  placeholder="e.g. AI Systems Engineer, Embedded Developer..."
                />
              </div>
            </div>

            {/* Resume Selection */}
            <div style={{ backgroundColor: '#f8fafc', border: '1px solid var(--border)', borderRadius: '14px', padding: '1.25rem', marginBottom: '1.5rem' }}>
              <label style={{ display: 'block', fontSize: '0.9rem', fontWeight: 800, color: '#0f172a', marginBottom: '0.8rem' }}>
                Resume Context (AI generates 5 tailored questions directly from your resume):
              </label>

              <div style={{ display: 'flex', gap: '0.85rem', marginBottom: '1rem', flexWrap: 'wrap' }}>
                {userProfile?.resume_text && (
                  <button
                    type="button"
                    className={`btn ${resumeMode === 'profile' ? 'btn-primary' : 'btn-secondary'}`}
                    onClick={() => setResumeMode('profile')}
                    style={{ fontSize: '0.85rem' }}
                  >
                    <FileCheck size={16} /> Use Attached Resume ({userProfile.resume_file_name})
                  </button>
                )}
                <button
                  type="button"
                  className={`btn ${resumeMode === 'upload' ? 'btn-primary' : 'btn-secondary'}`}
                  onClick={() => setResumeMode('upload')}
                  style={{ fontSize: '0.85rem' }}
                >
                  <Upload size={16} /> Upload New Resume (.pdf / .docx)
                </button>
              </div>

              {resumeMode === 'profile' && userProfile?.resume_text && (
                <div style={{ backgroundColor: '#f0fdf4', border: '1px solid #bbf7d0', borderRadius: '10px', padding: '0.85rem 1rem', fontSize: '0.85rem', color: '#166534' }}>
                  <b>Active Resume Loaded:</b> {userProfile.resume_file_name} ({userProfile.resume_text.split(/\s+/).length} words). Questions will reference your projects and skills automatically.
                </div>
              )}

              {resumeMode === 'upload' && (
                <div>
                  <input
                    type="file"
                    accept=".pdf,.docx"
                    onChange={e => setUploadedFile(e.target.files[0])}
                    style={{ padding: '0.6rem', backgroundColor: 'white' }}
                  />
                  {uploadedFile && (
                    <p style={{ fontSize: '0.82rem', color: '#16a34a', fontWeight: 600, marginTop: '0.4rem', marginBottom: 0 }}>
                      ✓ Selected: {uploadedFile.name} (will also sync to your candidate profile)
                    </p>
                  )}
                </div>
              )}
            </div>

            {/* What this Face Interview Measures */}
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '1rem', marginBottom: '1.5rem' }}>
              <div style={{ backgroundColor: '#eff6ff', borderRadius: '12px', padding: '0.9rem 1rem', border: '1px solid #dbeafe' }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '0.45rem', color: '#1d4ed8', fontWeight: 700, fontSize: '0.88rem', marginBottom: '0.25rem' }}>
                  <Eye size={16} /> Face & Eye Movement
                </div>
                <p style={{ fontSize: '0.8rem', color: '#1e3a8a', margin: 0 }}>
                  Tracks webcam eye contact %, gaze shifts, head stability, and facial composure in real time.
                </p>
              </div>
              <div style={{ backgroundColor: '#f5f3ff', borderRadius: '12px', padding: '0.9rem 1rem', border: '1px solid #ede9fe' }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '0.45rem', color: '#6d28d9', fontWeight: 700, fontSize: '0.88rem', marginBottom: '0.25rem' }}>
                  <Volume2 size={16} /> Speaking Tone & Pace
                </div>
                <p style={{ fontSize: '0.8rem', color: '#4c1d95', margin: 0 }}>
                  Analyzes vocal pitch variation (Hz), speaking pace (WPM), pauses, and filler words.
                </p>
              </div>
              <div style={{ backgroundColor: '#f0fdf4', borderRadius: '12px', padding: '0.9rem 1rem', border: '1px solid #dcfce7' }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '0.45rem', color: '#15803d', fontWeight: 700, fontSize: '0.88rem', marginBottom: '0.25rem' }}>
                  <Sparkles size={16} /> Pros, Cons & Coaching
                </div>
                <p style={{ fontSize: '0.8rem', color: '#14532d', margin: 0 }}>
                  Delivers a holistic debrief with pros, cons, sample answers, and targeted improvements.
                </p>
              </div>
            </div>

            <button
              className="btn btn-primary"
              style={{ width: '100%', padding: '0.95rem', fontSize: '1rem' }}
              disabled={loading || !apiStatus.configured}
              onClick={handleStartFaceInterview}
            >
              {loading ? loadingLabel : '🎥 Launch 5-Question AI Face Interview'}
            </button>
            {!apiStatus.configured && (
              <p style={{ fontSize: '0.82rem', color: '#dc2626', textAlign: 'center', marginTop: '0.6rem', marginBottom: 0 }}>
                Gemini API key required in .env to generate resume-tailored questions.
              </p>
            )}
          </div>

          {/* Past Face Interview History */}
          {historyList.length > 0 && (
            <div className="card">
              <h4 style={{ fontSize: '1.1rem', fontWeight: 800, marginBottom: '1rem' }}>
                Recent AI Face Interview Sessions ({historyList.length})
              </h4>
              <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
                {historyList.map(sess => (
                  <div
                    key={sess.id}
                    style={{
                      display: 'flex',
                      justifyContent: 'space-between',
                      alignItems: 'center',
                      border: '1px solid var(--border)',
                      borderRadius: '12px',
                      padding: '0.9rem 1.1rem',
                      backgroundColor: '#fafafa',
                      flexWrap: 'wrap',
                      gap: '0.75rem'
                    }}
                  >
                    <div>
                      <div style={{ fontWeight: 700, color: '#0f172a' }}>
                        {sess.candidate_name} — {sess.job_role} ({sess.difficulty})
                      </div>
                      <div style={{ fontSize: '0.8rem', color: '#64748b' }}>
                        {sess.timestamp} • Eye Contact: {sess.avg_eye_contact_pct}% • Tone: {sess.dominant_tone}
                      </div>
                    </div>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '0.85rem' }}>
                      <span className="badge badge-blue" style={{ fontSize: '0.88rem' }}>
                        Score: {sess.overall_score}/100
                      </span>
                      <button
                        className="btn btn-secondary"
                        style={{ padding: '0.4rem 0.85rem', fontSize: '0.82rem' }}
                        onClick={() => loadPastReport(sess)}
                      >
                        View Feedback <ArrowRight size={14} />
                      </button>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      )}

      {/* ===================================================================== */}
      {/* STAGE 2: LIVE CAMERA & AUDIO INTERVIEW STUDIO */}
      {/* ===================================================================== */}
      {stage === 'interview' && questions[currentQIndex] && (
        <div className="animate-fade-in" style={{ display: 'flex', flexDirection: 'column', gap: '1.4rem' }}>
          {/* Progress Header */}
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '0.5rem' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.6rem' }}>
              <span style={{ fontSize: '0.95rem', fontWeight: 800, color: 'var(--primary)' }}>
                QUESTION {currentQIndex + 1} OF {questions.length}
              </span>
              <span className="badge badge-blue">{effectiveRole}</span>
              <span className="badge badge-purple">{difficulty}</span>
              <span className="badge badge-green">Candidate: {candidateName}</span>
            </div>

            <button
              className="btn btn-secondary"
              style={{ padding: '0.35rem 0.75rem', fontSize: '0.8rem' }}
              onClick={() => setVoiceReaderEnabled(v => !v)}
            >
              {voiceReaderEnabled ? <Volume2 size={15} /> : <VolumeX size={15} />}
              {voiceReaderEnabled ? 'AI Voice On' : 'AI Voice Muted'}
            </button>
          </div>

          {/* Progress Bar */}
          <div style={{ width: '100%', height: '8px', backgroundColor: '#e2e8f0', borderRadius: '4px', overflow: 'hidden' }}>
            <div style={{
              width: `${((currentQIndex + 1) / questions.length) * 100}%`,
              height: '100%',
              background: 'linear-gradient(90deg, #2563eb, #7c3aed)',
              transition: 'width 0.3s ease'
            }} />
          </div>

          {hardwareError && (
            <div style={{ backgroundColor: '#fffbeb', border: '1px solid #fde68a', borderRadius: '12px', padding: '0.9rem 1.1rem', color: '#92400e', fontSize: '0.88rem' }}>
              <b>Hardware Notice:</b> {hardwareError}
              <button
                className="btn btn-secondary"
                style={{ marginLeft: '1rem', padding: '0.25rem 0.65rem', fontSize: '0.78rem' }}
                onClick={initCameraAndMic}
              >
                Retry Camera & Mic
              </button>
            </div>
          )}

          {/* Two-Column Studio Grid */}
          <div style={{ display: 'grid', gridTemplateColumns: '1.05fr 1fr', gap: '1.5rem', alignItems: 'start' }}>
            {/* LEFT: LIVE WEBCAM FEED & TELEMETRY HUD */}
            <div className="card" style={{ padding: '1rem' }}>
              <div style={{
                position: 'relative',
                width: '100%',
                aspectRatio: '4 / 3',
                backgroundColor: '#0f172a',
                borderRadius: '12px',
                overflow: 'hidden',
                marginBottom: '0.9rem'
              }}>
                <video
                  ref={videoRef}
                  autoPlay
                  muted
                  playsInline
                  style={{
                    width: '100%',
                    height: '100%',
                    objectFit: 'cover',
                    transform: 'scaleX(-1)',
                    display: cameraReady ? 'block' : 'none'
                  }}
                />
                <canvas ref={canvasRef} style={{ display: 'none' }} />

                {!cameraReady && (
                  <div style={{ height: '100%', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', color: '#94a3b8', padding: '1.5rem', textAlign: 'center' }}>
                    <VideoOff size={42} style={{ marginBottom: '0.75rem' }} />
                    <p style={{ fontSize: '0.9rem', margin: 0 }}>Camera feed inactive or awaiting permission</p>
                  </div>
                )}

                {/* Live Face Detection Bounding Boxes (aligned with mirrored video) */}
                {cameraReady && (liveTelemetry.face_boxes || []).map((box, idx) => {
                  const isMulti = (liveTelemetry.face_count || 0) > 1;
                  const boxColor = isMulti ? '#ef4444' : '#22c55e';
                  return (
                    <div
                      key={idx}
                      style={{
                        position: 'absolute',
                        left: `${(1 - box.x - box.w) * 100}%`,
                        top: `${box.y * 100}%`,
                        width: `${box.w * 100}%`,
                        height: `${box.h * 100}%`,
                        border: `2.5px solid ${boxColor}`,
                        borderRadius: '10px',
                        boxShadow: `0 0 0 1px rgba(15, 23, 42, 0.35)`,
                        pointerEvents: 'none',
                        transition: 'all 0.2s ease'
                      }}
                    >
                      <span style={{
                        position: 'absolute',
                        top: '-22px',
                        left: 0,
                        backgroundColor: boxColor,
                        color: 'white',
                        fontSize: '0.68rem',
                        fontWeight: 700,
                        padding: '1px 6px',
                        borderRadius: '4px',
                        whiteSpace: 'nowrap'
                      }}>
                        {isMulti ? `Face #${idx + 1} ⚠️` : 'Candidate ✓'}
                      </span>
                    </div>
                  );
                })}

                {/* Top Overlay Telemetry HUD */}
                {cameraReady && (
                  <div style={{ position: 'absolute', top: '12px', left: '12px', right: '12px', display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: '0.5rem' }}>
                    <div style={{
                      display: 'inline-flex',
                      alignItems: 'center',
                      gap: '0.4rem',
                      backgroundColor: isRecording ? 'rgba(220, 38, 38, 0.9)' : 'rgba(15, 23, 42, 0.72)',
                      color: 'white',
                      padding: '0.3rem 0.7rem',
                      borderRadius: '9999px',
                      fontSize: '0.78rem',
                      fontWeight: 700
                    }}>
                      <span style={{
                        width: '8px',
                        height: '8px',
                        borderRadius: '50%',
                        backgroundColor: isRecording ? '#ffffff' : '#22c55e'
                      }} />
                      {isRecording ? `REC ${recordingSec}s` : 'CAMERA READY'}
                    </div>

                    <div style={{
                      backgroundColor: liveTelemetry.multiple_faces_detected
                        ? 'rgba(220, 38, 38, 0.95)'
                        : !liveTelemetry.face_detected
                        ? 'rgba(217, 119, 6, 0.92)'
                        : liveTelemetry.eye_contact
                        ? 'rgba(16, 185, 129, 0.88)'
                        : 'rgba(245, 158, 11, 0.9)',
                      color: 'white',
                      padding: '0.3rem 0.7rem',
                      borderRadius: '9999px',
                      fontSize: '0.76rem',
                      fontWeight: 700,
                      display: 'inline-flex',
                      alignItems: 'center',
                      gap: '0.35rem'
                    }}>
                      {liveTelemetry.multiple_faces_detected ? (
                        <><AlertTriangle size={13} /> {liveTelemetry.face_count} Faces Detected!</>
                      ) : (
                        <><Eye size={13} /> {liveTelemetry.gaze_direction}</>
                      )}
                    </div>
                  </div>
                )}

                {/* Multiple Faces / No Face Warning Overlay */}
                {cameraReady && liveTelemetry.multiple_faces_detected && (
                  <div style={{
                    position: 'absolute',
                    top: '50px',
                    left: '12px',
                    right: '12px',
                    backgroundColor: 'rgba(220, 38, 38, 0.92)',
                    color: 'white',
                    padding: '0.55rem 0.85rem',
                    borderRadius: '10px',
                    fontSize: '0.8rem',
                    fontWeight: 700,
                    display: 'flex',
                    alignItems: 'center',
                    gap: '0.5rem',
                    boxShadow: '0 4px 12px rgba(0,0,0,0.25)'
                  }}>
                    <AlertTriangle size={18} />
                    <span>Warning: Multiple faces detected ({liveTelemetry.face_count} faces). Please ensure only you are in front of the camera.</span>
                  </div>
                )}

                {cameraReady && !liveTelemetry.face_detected && liveTelemetry.gaze_direction !== 'Initializing...' && (
                  <div style={{
                    position: 'absolute',
                    top: '50px',
                    left: '12px',
                    right: '12px',
                    backgroundColor: 'rgba(217, 119, 6, 0.92)',
                    color: 'white',
                    padding: '0.5rem 0.85rem',
                    borderRadius: '10px',
                    fontSize: '0.78rem',
                    fontWeight: 700,
                    display: 'flex',
                    alignItems: 'center',
                    gap: '0.45rem'
                  }}>
                    <AlertTriangle size={16} />
                    <span>No face detected — position your face clearly in the camera frame.</span>
                  </div>
                )}

                {/* Bottom Overlay Live Captions */}
                {isRecording && (
                  <div style={{
                    position: 'absolute',
                    bottom: '10px',
                    left: '10px',
                    right: '10px',
                    backgroundColor: 'rgba(15, 23, 42, 0.75)',
                    color: '#f8fafc',
                    padding: '0.5rem 0.75rem',
                    borderRadius: '8px',
                    fontSize: '0.8rem',
                    minHeight: '34px'
                  }}>
                    {liveTranscript ? `"${liveTranscript}"` : 'Listening for your spoken answer...'}
                  </div>
                )}
              </div>

              {/* Live Audio Speaking Tone Energy Bar + Telemetry Strip */}
              <div style={{ display: 'flex', flexDirection: 'column', gap: '0.6rem' }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '0.7rem' }}>
                  <Mic size={16} color={isRecording ? '#dc2626' : '#64748b'} />
                  <div style={{ flex: 1, height: '8px', backgroundColor: '#e2e8f0', borderRadius: '4px', overflow: 'hidden' }}>
                    <div style={{
                      width: `${volumeLevel}%`,
                      height: '100%',
                      background: 'linear-gradient(90deg, #22c55e, #3b82f6, #7c3aed)',
                      transition: 'width 0.08s linear'
                    }} />
                  </div>
                  <span style={{ fontSize: '0.76rem', fontWeight: 700, color: '#475569', minWidth: '75px', textAlign: 'right' }}>
                    {isRecording ? `Vol ${volumeLevel}%` : 'Mic Idle'}
                  </span>
                </div>

                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: '0.45rem', textAlign: 'center', fontSize: '0.74rem' }}>
                  <div style={{
                    backgroundColor: liveTelemetry.multiple_faces_detected ? '#fef2f2' : '#f8fafc',
                    padding: '0.45rem',
                    borderRadius: '8px',
                    border: `1px solid ${liveTelemetry.multiple_faces_detected ? '#fecaca' : 'var(--border)'}`
                  }}>
                    <div style={{ color: '#64748b' }}>Faces</div>
                    <div style={{
                      fontWeight: 700,
                      color: liveTelemetry.multiple_faces_detected ? '#dc2626' : liveTelemetry.face_count === 1 ? '#16a34a' : '#d97706'
                    }}>
                      {cameraReady ? (liveTelemetry.face_count === 1 ? '1 Face ✓' : `${liveTelemetry.face_count || 0} ${liveTelemetry.face_count > 1 ? '⚠️' : ''}`) : '—'}
                    </div>
                  </div>
                  <div style={{ backgroundColor: '#f8fafc', padding: '0.45rem', borderRadius: '8px', border: '1px solid var(--border)' }}>
                    <div style={{ color: '#64748b' }}>Framing</div>
                    <div style={{ fontWeight: 700, color: liveTelemetry.face_centered ? '#16a34a' : '#64748b' }}>
                      {cameraReady ? (liveTelemetry.face_centered ? 'Centered ✓' : liveTelemetry.face_detected ? 'Off-Center' : 'Missing') : 'Ready'}
                    </div>
                  </div>
                  <div style={{ backgroundColor: '#f8fafc', padding: '0.45rem', borderRadius: '8px', border: '1px solid var(--border)' }}>
                    <div style={{ color: '#64748b' }}>Eye Contact</div>
                    <div style={{ fontWeight: 700, color: liveTelemetry.eye_contact ? '#2563eb' : '#64748b' }}>
                      {cameraReady ? (liveTelemetry.eye_contact ? 'Focused ✓' : 'Look at Lens') : 'Tracking'}
                    </div>
                  </div>
                  <div style={{ backgroundColor: '#f8fafc', padding: '0.45rem', borderRadius: '8px', border: '1px solid var(--border)' }}>
                    <div style={{ color: '#64748b' }}>Lighting</div>
                    <div style={{ fontWeight: 700, color: liveTelemetry.lighting === 'Good' ? '#16a34a' : '#d97706' }}>
                      {cameraReady ? liveTelemetry.lighting : 'Ready'}
                    </div>
                  </div>
                </div>
              </div>
            </div>

            {/* RIGHT: QUESTION PROMPT & ANSWER CONTROLS */}
            <div style={{ display: 'flex', flexDirection: 'column', gap: '1.1rem' }}>
              <div className="card" style={{ borderLeft: '6px solid var(--primary)' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.5rem', flexWrap: 'wrap', gap: '0.4rem' }}>
                  <span style={{ fontSize: '0.78rem', fontWeight: 800, color: 'var(--primary)', textTransform: 'uppercase' }}>
                    {questions[currentQIndex].category}
                  </span>
                  {questions[currentQIndex].resume_anchor && (
                    <span className="badge badge-purple" style={{ fontSize: '0.72rem' }}>
                      Resume Anchor: {questions[currentQIndex].resume_anchor}
                    </span>
                  )}
                </div>

                <h3 style={{ fontSize: '1.22rem', fontWeight: 700, color: '#0f172a', lineHeight: 1.45, margin: '0 0 0.75rem 0' }}>
                  {questions[currentQIndex].question}
                </h3>

                <p style={{ fontSize: '0.83rem', color: '#64748b', margin: 0 }}>
                  <b>Interviewer Focus:</b> {questions[currentQIndex].key_focus}
                </p>
              </div>

              {/* Action Controls before Evaluation */}
              {!currentQuestionResult && (
                <div className="card">
                  {cameraReady ? (
                    <div style={{ display: 'flex', flexDirection: 'column', gap: '0.85rem' }}>
                      {!isRecording ? (
                        <button
                          className="btn btn-primary"
                          style={{ width: '100%', padding: '0.9rem', fontSize: '0.98rem' }}
                          disabled={loading}
                          onClick={startAnswering}
                        >
                          <Play size={18} /> Start Answering on Camera & Mic
                        </button>
                      ) : (
                        <button
                          className="btn btn-danger"
                          style={{ width: '100%', padding: '0.9rem', fontSize: '0.98rem' }}
                          disabled={loading}
                          onClick={() => stopAndEvaluateAnswer(false)}
                        >
                          <Square size={18} /> Stop & Submit Answer ({recordingSec}s)
                        </button>
                      )}

                      {loading && (
                        <div style={{ textAlign: 'center', fontSize: '0.88rem', color: 'var(--primary)', fontWeight: 600 }}>
                          {loadingLabel}
                        </div>
                      )}
                    </div>
                  ) : (
                    <div>
                      <label style={{ display: 'block', fontSize: '0.85rem', fontWeight: 700, marginBottom: '0.4rem' }}>
                        Text Fallback Answer (since camera/mic is unavailable):
                      </label>
                      <textarea
                        rows={4}
                        value={manualFallbackText}
                        onChange={e => setManualFallbackText(e.target.value)}
                        placeholder="Type your interview answer here..."
                        style={{ marginBottom: '0.8rem' }}
                      />
                      <button
                        className="btn btn-primary"
                        style={{ width: '100%' }}
                        disabled={loading}
                        onClick={() => stopAndEvaluateAnswer(true)}
                      >
                        {loading ? loadingLabel : 'Submit Text Answer'}
                      </button>
                    </div>
                  )}
                </div>
              )}

              {/* Instant Per-Question Feedback Card */}
              {currentQuestionResult && (
                <div className="card animate-fade-in" style={{ borderLeft: '6px solid #10b981' }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.9rem' }}>
                    <h4 style={{ fontSize: '1.1rem', fontWeight: 800, color: '#065f46', margin: 0 }}>
                      Question {currentQIndex + 1} Snapshot
                    </h4>
                    <span style={{ fontSize: '1.35rem', fontWeight: 800, color: currentQuestionResult.evaluation.relevance_score >= 7 ? '#10b981' : '#f59e0b' }}>
                      {currentQuestionResult.evaluation.relevance_score} / 10
                    </span>
                  </div>

                  {/* Mini Telemetry Pills */}
                  <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '0.5rem', marginBottom: '0.9rem' }}>
                    <div style={{ backgroundColor: '#eff6ff', padding: '0.5rem', borderRadius: '8px', textAlign: 'center' }}>
                      <div style={{ fontSize: '0.72rem', color: '#1e40af', fontWeight: 700 }}>Eye Contact</div>
                      <div style={{ fontSize: '1rem', fontWeight: 800, color: '#1d4ed8' }}>{currentQuestionResult.face.eye_contact_pct}%</div>
                    </div>
                    <div style={{ backgroundColor: '#f5f3ff', padding: '0.5rem', borderRadius: '8px', textAlign: 'center' }}>
                      <div style={{ fontSize: '0.72rem', color: '#5b21b6', fontWeight: 700 }}>Pace</div>
                      <div style={{ fontSize: '1rem', fontWeight: 800, color: '#6d28d9' }}>{currentQuestionResult.speech.wpm} WPM</div>
                    </div>
                    <div style={{ backgroundColor: '#f0fdf4', padding: '0.5rem', borderRadius: '8px', textAlign: 'center' }}>
                      <div style={{ fontSize: '0.72rem', color: '#166534', fontWeight: 700 }}>Tone</div>
                      <div style={{ fontSize: '0.82rem', fontWeight: 800, color: '#15803d', marginTop: '2px' }}>{currentQuestionResult.speech.tone_label}</div>
                    </div>
                  </div>

                  <div style={{ backgroundColor: '#f8fafc', padding: '0.7rem 0.9rem', borderRadius: '8px', fontSize: '0.84rem', color: '#334155', marginBottom: '0.9rem' }}>
                    <b>Captured Transcript:</b> "{currentQuestionResult.transcript}"
                  </div>

                  <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '0.75rem', marginBottom: '1rem', fontSize: '0.84rem' }}>
                    <div style={{ backgroundColor: '#f0fdf4', padding: '0.7rem', borderRadius: '8px', color: '#14532d' }}>
                      <b>Pros:</b>
                      <ul style={{ margin: '0.3rem 0 0 0', paddingLeft: '1.1rem' }}>
                        {currentQuestionResult.evaluation.pros.map((p, i) => <li key={i}>{p}</li>)}
                      </ul>
                    </div>
                    <div style={{ backgroundColor: '#fef2f2', padding: '0.7rem', borderRadius: '8px', color: '#7f1d1d' }}>
                      <b>Cons:</b>
                      <ul style={{ margin: '0.3rem 0 0 0', paddingLeft: '1.1rem' }}>
                        {currentQuestionResult.evaluation.cons.map((c, i) => <li key={i}>{c}</li>)}
                      </ul>
                    </div>
                  </div>

                  <button
                    className="btn btn-primary"
                    style={{ width: '100%', padding: '0.85rem' }}
                    disabled={loading}
                    onClick={handleNextOrFinish}
                  >
                    {loading
                      ? loadingLabel
                      : (currentQIndex + 1 < questions.length ? `Next Question (${currentQIndex + 2}/${questions.length}) →` : '🏁 Finish & Generate Complete Feedback Report')}
                  </button>
                </div>
              )}
            </div>
          </div>
        </div>
      )}

      {/* ===================================================================== */}
      {/* STAGE 3: COMPREHENSIVE FINAL FEEDBACK REPORT */}
      {/* ===================================================================== */}
      {stage === 'report' && finalReport && (
        <div className="animate-fade-in" style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
          {/* Hero Score Summary Card */}
          <div style={{
            background: 'linear-gradient(135deg, #1e3a8a 0%, #5b21b6 100%)',
            color: 'white',
            borderRadius: '18px',
            padding: '2rem 2.2rem',
            boxShadow: '0 12px 30px rgba(37, 99, 235, 0.25)'
          }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '1.2rem' }}>
              <div>
                <span style={{ backgroundColor: 'rgba(255,255,255,0.18)', padding: '0.3rem 0.8rem', borderRadius: '9999px', fontSize: '0.8rem', fontWeight: 700 }}>
                  {finalReport.overall_verdict}
                </span>
                <h3 style={{ fontSize: '1.75rem', fontWeight: 800, color: 'white', margin: '0.6rem 0 0.3rem 0' }}>
                  {finalReport.candidate_name} — {finalReport.job_role}
                </h3>
                <p style={{ color: '#e2e8f0', fontSize: '0.92rem', maxWidth: '680px', margin: 0, lineHeight: 1.55 }}>
                  {finalReport.executive_summary}
                </p>
              </div>

              <div style={{ textAlign: 'center', backgroundColor: 'rgba(255,255,255,0.14)', borderRadius: '16px', padding: '1rem 1.8rem' }}>
                <div style={{ fontSize: '0.78rem', fontWeight: 700, textTransform: 'uppercase', color: '#cbd5e1' }}>Overall Score</div>
                <div style={{ fontSize: '3rem', fontWeight: 800, lineHeight: 1.05 }}>{finalReport.overall_score}</div>
                <div style={{ fontSize: '0.8rem', color: '#e2e8f0' }}>out of 100</div>
              </div>
            </div>
          </div>

          {/* 3 Pillar Cards + Telemetry Metrics */}
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: '1.1rem' }}>
            <div className="card" style={{ textAlign: 'center' }}>
              <span style={{ fontSize: '0.78rem', fontWeight: 700, color: 'var(--text-muted)', textTransform: 'uppercase' }}>Answer Content</span>
              <div style={{ fontSize: '2.1rem', fontWeight: 800, color: '#2563eb', margin: '0.25rem 0' }}>
                {finalReport.content_score} <span style={{ fontSize: '0.95rem', color: '#94a3b8' }}>/ 10</span>
              </div>
              <span style={{ fontSize: '0.76rem', color: '#64748b' }}>50% Weight</span>
            </div>

            <div className="card" style={{ textAlign: 'center' }}>
              <span style={{ fontSize: '0.78rem', fontWeight: 700, color: 'var(--text-muted)', textTransform: 'uppercase' }}>Speaking Tone</span>
              <div style={{ fontSize: '2.1rem', fontWeight: 800, color: '#7c3aed', margin: '0.25rem 0' }}>
                {finalReport.tone_score} <span style={{ fontSize: '0.95rem', color: '#94a3b8' }}>/ 100</span>
              </div>
              <span className="badge badge-purple" style={{ fontSize: '0.74rem' }}>{finalReport.dominant_tone}</span>
            </div>

            <div className="card" style={{ textAlign: 'center' }}>
              <span style={{ fontSize: '0.78rem', fontWeight: 700, color: 'var(--text-muted)', textTransform: 'uppercase' }}>Eye Contact & Face</span>
              <div style={{ fontSize: '2.1rem', fontWeight: 800, color: '#10b981', margin: '0.25rem 0' }}>
                {finalReport.visual_score} <span style={{ fontSize: '0.95rem', color: '#94a3b8' }}>/ 100</span>
              </div>
              <span style={{ fontSize: '0.76rem', color: '#64748b' }}>{finalReport.avg_eye_contact_pct}% Lens Focus</span>
            </div>

            <div className="card" style={{ textAlign: 'center' }}>
              <span style={{ fontSize: '0.78rem', fontWeight: 700, color: 'var(--text-muted)', textTransform: 'uppercase' }}>Pace & Stability</span>
              <div style={{ fontSize: '1.65rem', fontWeight: 800, color: '#0f172a', margin: '0.35rem 0' }}>
                {finalReport.avg_wpm || 0} <span style={{ fontSize: '0.85rem', color: '#64748b' }}>WPM</span>
              </div>
              <span style={{ fontSize: '0.76rem', color: '#64748b' }}>Head Stability: {finalReport.head_stability_score}/100</span>
            </div>
          </div>

          {/* PROS & CONS CARDS */}
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1.4rem' }}>
            <div className="card" style={{ borderTop: '5px solid #10b981' }}>
              <h4 style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', color: '#065f46', fontSize: '1.15rem', fontWeight: 800, marginBottom: '0.85rem' }}>
                <ThumbsUp size={20} /> Pros (Strengths & Highlights)
              </h4>
              <ul style={{ paddingLeft: '1.25rem', color: '#1e293b', fontSize: '0.92rem', lineHeight: 1.7, margin: 0 }}>
                {(finalReport.pros || []).map((pro, idx) => (
                  <li key={idx} style={{ marginBottom: '0.35rem' }}>{pro}</li>
                ))}
              </ul>
            </div>

            <div className="card" style={{ borderTop: '5px solid #ef4444' }}>
              <h4 style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', color: '#991b1b', fontSize: '1.15rem', fontWeight: 800, marginBottom: '0.85rem' }}>
                <ThumbsDown size={20} /> Cons (Weaknesses & Gaps)
              </h4>
              <ul style={{ paddingLeft: '1.25rem', color: '#1e293b', fontSize: '0.92rem', lineHeight: 1.7, margin: 0 }}>
                {(finalReport.cons || []).map((con, idx) => (
                  <li key={idx} style={{ marginBottom: '0.35rem' }}>{con}</li>
                ))}
              </ul>
            </div>
          </div>

          {/* VOCAL TONE & BODY LANGUAGE / EYE MOVEMENT CARDS */}
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1.4rem' }}>
            <div className="card" style={{ borderLeft: '5px solid #7c3aed' }}>
              <h4 style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', color: '#5b21b6', fontSize: '1.08rem', fontWeight: 800, marginBottom: '0.6rem' }}>
                <Volume2 size={19} /> Speaking Tone & Acoustic Analysis
              </h4>
              <p style={{ color: '#334155', fontSize: '0.92rem', lineHeight: 1.65, marginBottom: '0.8rem' }}>
                {finalReport.tone_feedback}
              </p>
              {finalReport.metrics?.speech && (
                <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.45rem' }}>
                  <span className="badge badge-purple">Pace: {finalReport.metrics.speech.avg_wpm} WPM</span>
                  <span className="badge badge-blue">Fillers: {finalReport.metrics.speech.total_fillers}</span>
                  {finalReport.metrics.speech.avg_pitch_hz && (
                    <span className="badge badge-green">
                      Pitch: {finalReport.metrics.speech.avg_pitch_hz} Hz (±{finalReport.metrics.speech.avg_pitch_std_hz} Hz)
                    </span>
                  )}
                </div>
              )}
            </div>

            <div className="card" style={{ borderLeft: '5px solid #2563eb' }}>
              <h4 style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', color: '#1e40af', fontSize: '1.08rem', fontWeight: 800, marginBottom: '0.6rem' }}>
                <Eye size={19} /> Face, Eye Movement & Body Language
              </h4>
              <p style={{ color: '#334155', fontSize: '0.92rem', lineHeight: 1.65, marginBottom: '0.8rem' }}>
                {finalReport.body_language_feedback}
              </p>
              {finalReport.metrics?.face && (
                <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.45rem' }}>
                  <span className="badge badge-blue">Eye Contact: {finalReport.metrics.face.eye_contact_pct}%</span>
                  <span className="badge badge-green">Stability: {finalReport.metrics.face.head_stability_score}/100</span>
                  <span className="badge badge-purple">Gaze Shifts: {finalReport.metrics.face.eye_movement_shifts}</span>
                  {(finalReport.metrics.face.multiple_faces_frames || 0) > 0 ? (
                    <span className="badge" style={{ backgroundColor: '#fef2f2', color: '#dc2626', border: '1px solid #fecaca' }}>
                      ⚠️ Multi-Face Alerts: {finalReport.metrics.face.multiple_faces_frames} frames ({finalReport.metrics.face.multiple_faces_pct}%)
                    </span>
                  ) : (
                    <span className="badge badge-green">Single Candidate Verified ✓</span>
                  )}
                </div>
              )}
            </div>
          </div>

          {/* IMPROVEMENTS & ROADMAP */}
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1.4rem' }}>
            <div className="card" style={{ borderLeft: '5px solid #f59e0b' }}>
              <h4 style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', color: '#92400e', fontSize: '1.08rem', fontWeight: 800, marginBottom: '0.75rem' }}>
                <TrendingUp size={19} /> Key Improvements Required
              </h4>
              <ul style={{ paddingLeft: '1.25rem', color: '#334155', fontSize: '0.92rem', lineHeight: 1.7, margin: 0 }}>
                {(finalReport.improvements || []).map((imp, idx) => (
                  <li key={idx} style={{ marginBottom: '0.35rem' }}>{imp}</li>
                ))}
              </ul>
            </div>

            <div className="card" style={{ borderLeft: '5px solid #0ea5e9' }}>
              <h4 style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', color: '#0369a1', fontSize: '1.08rem', fontWeight: 800, marginBottom: '0.75rem' }}>
                <Award size={19} /> Personalized Action Roadmap
              </h4>
              <ol style={{ paddingLeft: '1.25rem', color: '#334155', fontSize: '0.92rem', lineHeight: 1.7, margin: 0 }}>
                {(finalReport.study_roadmap || []).map((step, idx) => (
                  <li key={idx} style={{ marginBottom: '0.35rem' }}>{step}</li>
                ))}
              </ol>
            </div>
          </div>

          {/* PER-QUESTION DETAILED BREAKDOWN */}
          <div className="card">
            <h4 style={{ fontSize: '1.15rem', fontWeight: 800, marginBottom: '1rem' }}>
              Question-by-Question Detailed Review ({(finalReport.answers || []).length} Questions)
            </h4>
            <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
              {(finalReport.answers || []).map((ans, idx) => (
                <div key={idx} style={{ border: '1px solid var(--border)', borderRadius: '14px', padding: '1.15rem', backgroundColor: '#fafafa' }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', gap: '1rem', marginBottom: '0.6rem', flexWrap: 'wrap' }}>
                    <div>
                      <span className="badge badge-blue" style={{ marginRight: '0.45rem' }}>Q{idx + 1}: {ans.category}</span>
                      {ans.resume_anchor && (
                        <span className="badge badge-purple" style={{ fontSize: '0.72rem' }}>{ans.resume_anchor}</span>
                      )}
                      <h5 style={{ fontSize: '1.02rem', fontWeight: 700, color: '#0f172a', margin: '0.5rem 0 0 0' }}>
                        {ans.question_text}
                      </h5>
                    </div>
                    <span style={{ fontSize: '1.15rem', fontWeight: 800, color: ans.relevance_score >= 7 ? '#10b981' : '#2563eb' }}>
                      {ans.relevance_score} / 10
                    </span>
                  </div>

                  <div style={{ backgroundColor: 'white', border: '1px solid var(--border)', borderRadius: '10px', padding: '0.75rem 0.9rem', fontSize: '0.86rem', color: '#334155', marginBottom: '0.75rem' }}>
                    <b>Your Spoken Answer:</b> "{ans.transcript}"
                    <div style={{ display: 'flex', gap: '1rem', marginTop: '0.4rem', fontSize: '0.78rem', color: '#64748b', flexWrap: 'wrap' }}>
                      <span>Pace: <b>{ans.wpm} WPM</b></span>
                      <span>Tone: <b>{ans.tone_label}</b></span>
                      <span>Eye Contact: <b>{ans.eye_contact_pct}%</b></span>
                      <span>Head Stability: <b>{ans.head_stability_score}/100</b></span>
                      <span>Fillers: <b>{ans.filler_count}</b></span>
                    </div>
                  </div>

                  <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '0.75rem', fontSize: '0.84rem', marginBottom: '0.75rem' }}>
                    <div style={{ backgroundColor: '#f0fdf4', padding: '0.7rem', borderRadius: '8px', color: '#14532d' }}>
                      <b>Pros:</b>
                      <ul style={{ margin: '0.25rem 0 0 0', paddingLeft: '1.1rem' }}>
                        {(ans.pros || []).map((p, i) => <li key={i}>{p}</li>)}
                      </ul>
                    </div>
                    <div style={{ backgroundColor: '#fef2f2', padding: '0.7rem', borderRadius: '8px', color: '#7f1d1d' }}>
                      <b>Cons:</b>
                      <ul style={{ margin: '0.25rem 0 0 0', paddingLeft: '1.1rem' }}>
                        {(ans.cons || []).map((c, i) => <li key={i}>{c}</li>)}
                      </ul>
                    </div>
                  </div>

                  {ans.improvements && (
                    <p style={{ fontSize: '0.84rem', color: '#92400e', backgroundColor: '#fffbeb', padding: '0.6rem 0.85rem', borderRadius: '8px', margin: '0 0 0.65rem 0' }}>
                      <b>Improvement Tip:</b> {ans.improvements}
                    </p>
                  )}

                  {ans.sample_answer && (
                    <div style={{ backgroundColor: '#f5f3ff', border: '1px solid #ddd6fe', borderRadius: '8px', padding: '0.7rem 0.9rem', fontSize: '0.84rem', color: '#4c1d95' }}>
                      <b>Ideal Model Answer:</b> {ans.sample_answer}
                    </div>
                  )}
                </div>
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
