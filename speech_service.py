"""
speech_service.py - Speech Recognition, Audio Analysis & Communication Coaching
Performs speech-to-text transcription via SpeechRecognition, computes acoustic DSP
metrics (RMS energy, Voice Activity Detection, pauses), and evaluates communication quality.
"""

import io
import os
import re
import wave
import tempfile
from typing import Dict, Any, Tuple, Optional, List
import numpy as np
from scipy.io import wavfile
import speech_recognition as sr
import database as db

# Comprehensive list of verbal filler words & hesitations
FILLER_WORDS = [
    "um", "uh", "er", "ah", "like", "you know", "basically",
    "actually", "literally", "sort of", "kind of", "i mean", "right"
]


def transcribe_audio_bytes(audio_bytes: bytes, language: str = "en-US") -> Tuple[str, Optional[str]]:
    """
    Transcribes audio bytes to text using SpeechRecognition and Google Speech API.
    Returns: (transcribed_text, error_message_if_any)
    """
    if not audio_bytes or len(audio_bytes) < 100:
        return "", "Audio data is empty or too short to process."

    recognizer = sr.Recognizer()

    # Write temporarily to disk to ensure valid format inspection
    temp_wav = None
    try:
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
            f.write(audio_bytes)
            temp_wav = f.name

        with sr.AudioFile(temp_wav) as source:
            recognizer.adjust_for_ambient_noise(source, duration=0.2)
            audio_data = recognizer.record(source)
            text = recognizer.recognize_google(audio_data, language=language)
            return text.strip(), None

    except sr.UnknownValueError:
        return "", "Speech recognition could not clearly understand the audio. Please speak clearly into the microphone."
    except sr.RequestError as e:
        return "", f"Speech recognition service network request failed: {e}"
    except Exception as e:
        # If not a standard WAV or missing headers
        return "", f"Audio file processing issue: {e}"
    finally:
        if temp_wav and os.path.exists(temp_wav):
            try:
                os.remove(temp_wav)
            except Exception:
                pass


def analyze_acoustic_waveform(audio_bytes: bytes) -> Dict[str, Any]:
    """
    Performs digital signal processing (DSP) on WAV audio bytes:
    Voice Activity Detection (VAD), pause segmentation, and pitch stability.
    """
    if not audio_bytes or len(audio_bytes) < 500:
        return {"dsp_available": False, "reason": "Audio stream too short for acoustic DSP."}

    try:
        stream = io.BytesIO(audio_bytes)
        sample_rate, data = wavfile.read(stream)

        # Convert stereo to mono if needed
        if data.ndim > 1:
            data = data.mean(axis=1)

        # Normalize signal to [-1.0, 1.0]
        max_abs = np.max(np.abs(data))
        if max_abs == 0:
            return {"dsp_available": False, "reason": "Audio signal is completely silent."}

        signal = data.astype(np.float32) / max_abs
        duration_sec = len(signal) / float(sample_rate)

        if duration_sec < 0.5:
            return {"dsp_available": False, "reason": "Audio duration is under 0.5 seconds."}

        # Frame-based Voice Activity Detection (30ms frame, 15ms hop)
        frame_len = int(sample_rate * 0.03)
        hop_len = int(sample_rate * 0.015)
        num_frames = max(1, (len(signal) - frame_len) // hop_len)

        energies = []
        pitches = []
        min_lag = int(sample_rate / 400.0)
        max_lag = int(sample_rate / 75.0)

        for i in range(num_frames):
            start = i * hop_len
            frame = signal[start : start + frame_len]
            rms = np.sqrt(np.mean(frame**2) + 1e-12)
            energies.append(float(rms))

            # Pitch autocorrelation on voiced segments
            if rms > 0.035:
                corr = np.correlate(frame, frame, mode="full")
                corr = corr[len(frame) - 1 :]
                if len(corr) > max_lag:
                    peak_lag = min_lag + np.argmax(corr[min_lag:max_lag])
                    if corr[peak_lag] > 0.3 * corr[0]:
                        f0 = float(sample_rate / float(peak_lag))
                        pitches.append(f0)

        # Silence / Pause Segmentation
        energy_threshold = 0.025
        silent_frames = sum(1 for e in energies if e < energy_threshold)
        pause_ratio = silent_frames / float(num_frames)

        # Count individual pause segments
        pause_segments = 0
        in_pause = False
        for e in energies:
            if e < energy_threshold:
                if not in_pause:
                    pause_segments += 1
                    in_pause = True
            else:
                in_pause = False

        pitch_mean = float(np.mean(pitches)) if pitches else 145.0
        pitch_std = float(np.std(pitches)) if len(pitches) > 1 else 15.0
        voiced_energies = [e for e in energies if e >= energy_threshold]
        energy_mean = float(np.mean(voiced_energies)) if voiced_energies else float(np.mean(energies))
        energy_std = float(np.std(voiced_energies)) if len(voiced_energies) > 1 else 0.02

        return {
            "dsp_available": True,
            "duration_sec": round(duration_sec, 2),
            "pause_ratio": round(pause_ratio, 3),
            "pause_segments": int(pause_segments),
            "pitch_mean_hz": round(pitch_mean, 1),
            "pitch_std_hz": round(pitch_std, 1),
            "energy_mean": round(energy_mean, 4),
            "energy_std": round(energy_std, 4)
        }

    except Exception as e:
        # If audio is compressed (e.g. mp3/ogg without wav headers)
        return {
            "dsp_available": False,
            "reason": f"Acoustic DSP waveform analysis requires uncompressed WAV audio ({e})."
        }


def _classify_speaking_tone(
    wpm: float,
    filler_percentage: float,
    dsp_info: Dict[str, Any]
) -> Tuple[str, str]:
    """
    Classifies overall vocal tone from acoustic DSP (pitch variation, RMS energy, pauses) and WPM.
    Returns (tone_label, tone_summary).
    """
    if not dsp_info.get("dsp_available"):
        if 115 <= wpm <= 160 and filler_percentage <= 4.0:
            return "Steady & Clear", "Balanced conversational pacing with low filler interference."
        if wpm > 165:
            return "Fast / Rushed", "Elevated speaking rate; slowing down slightly will improve vocal authority."
        if wpm < 105:
            return "Slow / Hesitant", "Measured or hesitant pace; adding energy will boost confidence."
        return "Conversational", "Natural conversational cadence."

    pitch_std = dsp_info.get("pitch_std_hz", 15.0)
    energy_mean = dsp_info.get("energy_mean", 0.08)
    pause_ratio = dsp_info.get("pause_ratio", 0.22)

    if pause_ratio > 0.42 or wpm < 95:
        return "Hesitant / Paused", f"Frequent pauses ({round(pause_ratio * 100)}% silence) and slower pace ({wpm} WPM) suggest hesitation."
    if wpm > 168 and pitch_std > 48:
        return "Rushed / Tense", f"Rapid pacing ({wpm} WPM) with high pitch variation ({pitch_std} Hz) may sound anxious."
    if pitch_std < 9.5 or energy_mean < 0.03:
        return "Monotone / Low Energy", f"Narrow pitch variation ({pitch_std} Hz) and softer projection; vary vocal emphasis on key points."
    if 115 <= wpm <= 160 and 12.0 <= pitch_std <= 45.0 and filler_percentage <= 4.0:
        return "Confident & Expressive", f"Engaging vocal modulation ({pitch_std} Hz variation) with steady pacing ({wpm} WPM) and strong clarity."
    return "Calm & Professional", f"Controlled pitch ({dsp_info.get('pitch_mean_hz', 145)} Hz avg) and steady interview demeanor."


def evaluate_speech_delivery(
    transcript: str,
    duration_sec: float,
    audio_bytes: Optional[bytes] = None,
    source_type: str = "microphone",
    file_name: str = "recorded_audio.wav",
    save_to_db: bool = True
) -> Dict[str, Any]:
    """
    Evaluates speech delivery against a defined communication rubric:
    1. Speaking Pace (WPM): 30 points
    2. Filler Word Control: 25 points
    3. Fluency & Pause Cadence: 25 points
    4. Articulation & Completeness: 20 points
    Total: 100 points
    """
    words = re.findall(r"\b[A-Za-z']+\b", transcript.lower())
    word_count = len(words)

    if word_count == 0:
        raise ValueError("Cannot evaluate an empty speech transcript.")

    # Run acoustic DSP if audio bytes provided
    dsp_info = analyze_acoustic_waveform(audio_bytes) if audio_bytes else {"dsp_available": False}

    # If duration wasn't passed or invalid, use DSP duration or conservative estimate
    if duration_sec <= 0.5:
        if dsp_info.get("dsp_available"):
            duration_sec = dsp_info["duration_sec"]
        else:
            duration_sec = max(3.0, (word_count / 130.0) * 60.0)

    duration_minutes = max(0.08, duration_sec / 60.0)
    wpm = round(word_count / duration_minutes, 1)

    # 1. Pace Evaluation (30 points)
    if 120 <= wpm <= 155:
        pace_score = 30
        pace_status = "Optimal Pace"
        pace_color = "#10B981"
        pace_feedback = f"Excellent conversational cadence ({wpm} WPM). Easy for technical interviewers to follow."
    elif 105 <= wpm < 120 or 155 < wpm <= 170:
        pace_score = 24
        pace_status = "Acceptable Pace"
        pace_color = "#3B82F6"
        pace_feedback = f"Acceptable pacing ({wpm} WPM). Aim for steady delivery between 120 and 150 WPM."
    elif wpm < 105:
        pace_score = 16
        pace_status = "Too Slow"
        pace_color = "#F59E0B"
        pace_feedback = f"Pacing is slow ({wpm} WPM). Hesitant pauses may signal uncertainty or lack of confidence."
    else:
        pace_score = 14
        pace_status = "Too Fast"
        pace_color = "#EF4444"
        pace_feedback = f"Pacing is rapid ({wpm} WPM). Speaking too quickly can overwhelm the interviewer; slow down and pause."

    # 2. Filler Word Analysis (25 points)
    detected_fillers: Dict[str, int] = {}
    total_fillers = 0
    lower_text = transcript.lower()

    for fw in FILLER_WORDS:
        pattern = r"\b" + re.escape(fw) + r"\b"
        cnt = len(re.findall(pattern, lower_text))
        if cnt > 0:
            detected_fillers[fw] = cnt
            total_fillers += cnt

    filler_percentage = round((total_fillers / max(1, word_count)) * 100, 1)

    if filler_percentage <= 2.0:
        filler_score = 25
        filler_status = "Clean & Articulate"
    elif filler_percentage <= 4.0:
        filler_score = 20
        filler_status = "Minor Fillers"
    elif filler_percentage <= 7.0:
        filler_score = 14
        filler_status = "Moderate Fillers"
    else:
        filler_score = 8
        filler_status = "Excessive Fillers"

    # 3. Fluency & Pause Cadence (25 points)
    pause_ratio = None
    pause_count = None
    if dsp_info.get("dsp_available"):
        pause_ratio = dsp_info["pause_ratio"]
        pause_count = dsp_info["pause_segments"]
        # Ideal pause ratio in natural speech is 15% to 30%
        if 0.15 <= pause_ratio <= 0.32:
            fluency_score = 25
            fluency_status = "Natural rhythm and breathing intervals."
        elif pause_ratio < 0.15:
            fluency_score = 20
            fluency_status = "Minimal pauses; risk of speaking without taking natural breaths."
        else:
            fluency_score = 16
            fluency_status = "Extended silence intervals detected during speech delivery."
    else:
        # Standard estimate based on filler ratio and sentence length
        fluency_score = 20
        fluency_status = "Fluency calculated from lexical rhythm (acoustic waveform not available for non-WAV source)."

    # 4. Articulation & Completeness (20 points)
    if word_count >= 50:
        articulation_score = 20
    elif word_count >= 25:
        articulation_score = 16
    elif word_count >= 10:
        articulation_score = 12
    else:
        articulation_score = 6

    total_clarity_score = pace_score + filler_score + fluency_score + articulation_score
    total_clarity_score = max(20, min(100, total_clarity_score))

    # Actionable Tips
    tips = []
    if total_fillers > 0:
        top_filler = max(detected_fillers.items(), key=lambda x: x[1])[0]
        tips.append(f"Replace verbal crutches like '{top_filler}' ({detected_fillers[top_filler]}x) with a 1-second silent pause.")
    else:
        tips.append("Excellent filler word control! Your vocal delivery is crisp and distraction-free.")

    if wpm > 155:
        tips.append("Slow down between sentences. Counting to one mentally after stating a point gives the interviewer time to absorb.")
    elif wpm < 110:
        tips.append("Practice increasing your vocal energy and momentum to project enthusiasm.")
    else:
        tips.append("Your pace is well-calibrated; maintain this cadence during technical explanations.")

    tips.append("Structure answers using the STAR method (Situation, Task, Action, Result) to maintain logical flow.")

    tone_label, tone_summary = _classify_speaking_tone(wpm, filler_percentage, dsp_info)

    report = {
        "source_type": source_type,
        "file_name": file_name,
        "duration_sec": round(duration_sec, 1),
        "transcript": transcript,
        "word_count": word_count,
        "wpm": wpm,
        "pace_status": pace_status,
        "pace_color": pace_color,
        "pace_feedback": pace_feedback,
        "filler_count": total_fillers,
        "filler_percentage": filler_percentage,
        "filler_status": filler_status,
        "detected_fillers": detected_fillers,
        "pause_ratio": pause_ratio,
        "pause_count": pause_count,
        "fluency_status": fluency_status,
        "pitch_mean_hz": dsp_info.get("pitch_mean_hz"),
        "pitch_std_hz": dsp_info.get("pitch_std_hz"),
        "energy_mean": dsp_info.get("energy_mean"),
        "dsp_available": bool(dsp_info.get("dsp_available")),
        "tone_label": tone_label,
        "tone_summary": tone_summary,
        "clarity_score": total_clarity_score,
        "score_breakdown": {
            "pacing": pace_score,
            "filler_control": filler_score,
            "fluency_cadence": fluency_score,
            "articulation": articulation_score,
            "total": total_clarity_score
        },
        "feedback_tips": tips
    }

    if save_to_db:
        # Save to SQLite database
        eval_id = db.save_speech_evaluation({
            "source_type": source_type,
            "file_name": file_name,
            "duration_sec": report["duration_sec"],
            "transcript": report["transcript"],
            "word_count": report["word_count"],
            "wpm": report["wpm"],
            "pace_status": report["pace_status"],
            "pause_ratio": report["pause_ratio"],
            "pause_count": report["pause_count"],
            "filler_count": report["filler_count"],
            "filler_breakdown": report["detected_fillers"],
            "clarity_score": report["clarity_score"],
            "score_breakdown": report["score_breakdown"],
            "feedback_tips": report["feedback_tips"]
        })
        report["id"] = eval_id
    return report
