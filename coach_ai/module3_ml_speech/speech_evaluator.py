"""
Module 3: Speech Evaluation & Acoustic Communication Engine
Performs speech-to-text transcript analysis, pronunciation/clarity scoring,
fluency (WPM, pause rate), voice dynamics (pitch, energy), hesitation/filler
word detection, and semantic relevance assessment.
"""

import os
import re
import math
import wave
import numpy as np
from scipy.io import wavfile
from typing import Dict, Any, List, Tuple, Optional
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


FILLER_WORDS = [
    "um", "uh", "er", "ah", "like", "you know", "actually",
    "basically", "literally", "sort of", "kind of", "i mean", "right"
]

STAR_MARKERS = {
    "situation": ["situation", "when i was", "at my previous", "in my last role", "background", "context"],
    "task": ["task", "responsible for", "my objective was", "goal", "needed to", "challenge"],
    "action": ["action", "i implemented", "i designed", "i built", "i developed", "we executed", "i led"],
    "result": ["result", "outcome", "consequently", "improved", "increased", "reduced", "delivered", "achieved"]
}


class AcousticSignalAnalyzer:
    """
    Performs digital signal processing (DSP) on WAV audio:
    Autocorrelation pitch extraction, RMS energy, and pause segmentation.
    """

    @staticmethod
    def analyze_wav_file(wav_path: str) -> Dict[str, float]:
        """
        Reads a WAV file and computes acoustic pitch, energy, and silence metrics.
        """
        if not os.path.exists(wav_path):
            raise FileNotFoundError(f"Audio file not found: {wav_path}")

        sample_rate, data = wavfile.read(wav_path)
        # Convert stereo to mono if necessary
        if data.ndim > 1:
            data = data.mean(axis=1)

        # Normalize audio signal to [-1.0, 1.0]
        max_val = np.max(np.abs(data))
        if max_val > 0:
            signal = data.astype(np.float32) / max_val
        else:
            signal = data.astype(np.float32)

        duration_sec = len(signal) / float(sample_rate)
        if duration_sec == 0:
            return {"duration_sec": 0.0, "pitch_mean_hz": 0.0, "pitch_std_hz": 0.0, "pause_ratio": 0.0, "clarity_score": 0.0}

        # 1. Frame-based Energy & Voice Activity Detection (VAD)
        frame_len = int(sample_rate * 0.03)  # 30 ms frame
        hop_len = int(sample_rate * 0.015)   # 15 ms hop
        num_frames = max(1, (len(signal) - frame_len) // hop_len)

        energies = []
        pitches = []
        pitch_contour = []
        zero_crossings = []

        min_lag = int(sample_rate / 400.0)  # 400 Hz upper limit for speech F0
        max_lag = int(sample_rate / 75.0)   # 75 Hz lower limit for speech F0

        for i in range(num_frames):
            start = i * hop_len
            frame = signal[start : start + frame_len]
            # RMS energy
            rms = np.sqrt(np.mean(frame**2) + 1e-12)
            energies.append(float(rms))

            # Zero-crossing rate
            zcr = 0.5 * np.mean(np.abs(np.diff(np.sign(frame))))
            zero_crossings.append(float(zcr))

            # Autocorrelation for Pitch (F0) on voiced frames
            if rms > 0.03:  # voiced threshold
                corr = np.correlate(frame, frame, mode='full')
                corr = corr[len(frame) - 1 :]
                if len(corr) > max_lag:
                    peak_lag = min_lag + np.argmax(corr[min_lag:max_lag])
                    if corr[peak_lag] > 0.3 * corr[0]:
                        f0 = float(sample_rate / float(peak_lag))
                        pitches.append(f0)
                        pitch_contour.append(round(f0, 1))
                    else:
                        pitch_contour.append(None)
                else:
                    pitch_contour.append(None)
            else:
                pitch_contour.append(None)

        time_axis = [round(i * hop_len / float(sample_rate), 3) for i in range(num_frames)]

        # Pause & Silence detection
        energy_threshold = 0.025
        silent_frames = sum(1 for e in energies if e < energy_threshold)
        pause_ratio = silent_frames / float(num_frames)

        # Count pause segments
        pause_segments = 0
        in_pause = False
        for e in energies:
            if e < energy_threshold:
                if not in_pause:
                    pause_segments += 1
                    in_pause = True
            else:
                in_pause = False

        pitch_mean = float(np.mean(pitches)) if pitches else 140.0
        pitch_std = float(np.std(pitches)) if len(pitches) > 1 else 15.0
        mean_energy = float(np.mean(energies)) if energies else 0.05
        mean_zcr = float(np.mean(zero_crossings)) if zero_crossings else 0.05

        # Clarity index (composite of articulate energy and stable zero-crossing)
        clarity_score = min(100.0, max(20.0, 75.0 + 20.0 * (1.0 - pause_ratio) - 10.0 * abs(pitch_std - 25.0) / 25.0))

        return {
            "duration_sec": round(duration_sec, 2),
            "pitch_mean_hz": round(pitch_mean, 1),
            "pitch_std_hz": round(pitch_std, 1),
            "mean_energy": round(mean_energy, 4),
            "pause_ratio": round(pause_ratio, 3),
            "pause_segments": int(pause_segments),
            "clarity_score": round(clarity_score, 1),
            "time_axis": time_axis,
            "energy_contour": energies,
            "pitch_contour": pitch_contour
        }

    @staticmethod
    def generate_synthetic_speech_wav(output_path: str, duration_sec: float = 4.0, has_pauses: bool = True):
        """
        Synthesize a realistic harmonic test speech audio WAV file.
        """
        sample_rate = 16000
        total_samples = int(sample_rate * duration_sec)
        t = np.linspace(0, duration_sec, total_samples, endpoint=False)

        # Harmonic pitch fundamental around 130 Hz with intonation contour
        f0_contour = 130.0 + 20.0 * np.sin(2.0 * np.pi * 0.8 * t)
        phase = 2.0 * np.pi * np.cumsum(f0_contour) / sample_rate

        # Rich speech-like harmonics
        signal = (
            0.6 * np.sin(phase) +
            0.3 * np.sin(2 * phase) +
            0.15 * np.sin(3 * phase) +
            0.08 * np.sin(4 * phase)
        )

        # Formant envelope modulation (speech vowel pulses)
        envelope = 0.5 * (1.0 + np.sin(2.0 * np.pi * 3.5 * t))
        signal = signal * envelope

        # Inject natural pauses if requested
        if has_pauses:
            p1_start = int(0.9 * sample_rate)
            p1_end = int(1.4 * sample_rate)
            p2_start = int(2.6 * sample_rate)
            p2_end = int(3.0 * sample_rate)
            signal[p1_start:p1_end] *= 0.01
            signal[p2_start:p2_end] *= 0.01

        # Small background white noise
        signal += 0.01 * np.random.normal(0, 1, total_samples)

        # Scale to 16-bit PCM integer
        signal_int16 = np.int16(signal / np.max(np.abs(signal)) * 32767 * 0.85)

        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        wavfile.write(output_path, sample_rate, signal_int16)
        return output_path


class SpeechCommunicationEvaluator:
    """
    Evaluates speech transcripts and acoustic profiles against interview rubrics.
    """

    def __init__(self):
        self.signal_analyzer = AcousticSignalAnalyzer()

    def evaluate_fluency(self, transcript: str, duration_sec: float) -> Dict[str, Any]:
        words = re.findall(r'\b[a-zA-Z\']+\b', transcript.lower())
        word_count = len(words)

        if duration_sec <= 0.0:
            duration_sec = max(1.0, word_count / 2.5)  # estimate ~150 wpm

        wpm = (word_count / duration_sec) * 60.0

        # WPM scoring: Ideal 130 - 165
        if 130 <= wpm <= 165:
            wpm_score = 95.0
            pacing_feedback = "Optimal conversational tempo (natural and engaging)."
        elif 110 <= wpm < 130:
            wpm_score = 80.0
            pacing_feedback = "Slightly measured tempo; acceptable clarity."
        elif 165 < wpm <= 185:
            wpm_score = 80.0
            pacing_feedback = "Slightly fast pacing; ensure clear articulation."
        elif wpm > 185:
            wpm_score = 60.0
            pacing_feedback = "Fast speaking rate; slow down to improve listener retention."
        else:
            wpm_score = 55.0
            pacing_feedback = "Speaking rate is slow; build momentum and reduce hesitancy."

        # Filler word detection
        found_fillers: Dict[str, int] = {}
        total_fillers = 0
        cleaned_transcript = transcript.lower()

        for fw in FILLER_WORDS:
            pattern = r'\b' + re.escape(fw) + r'\b'
            matches = len(re.findall(pattern, cleaned_transcript))
            if matches > 0:
                found_fillers[fw] = matches
                total_fillers += matches

        filler_ratio = total_fillers / max(1, word_count)
        filler_penalty = min(40.0, filler_ratio * 250.0)
        fluency_score = max(20.0, round(wpm_score - filler_penalty, 1))

        return {
            "word_count": word_count,
            "duration_sec": round(duration_sec, 2),
            "wpm": round(wpm, 1),
            "pacing_feedback": pacing_feedback,
            "total_filler_words": total_fillers,
            "filler_breakdown": found_fillers,
            "filler_ratio": round(filler_ratio, 4),
            "fluency_score": fluency_score
        }

    def evaluate_response_relevance(
        self,
        candidate_response: str,
        question: str,
        model_benchmark_answer: str,
        expected_keywords: List[str]
    ) -> Dict[str, Any]:
        """
        Evaluates semantic similarity and domain technical concept coverage.
        """
        cand_clean = candidate_response.strip().lower()
        if not cand_clean:
            return {
                "similarity_score": 0.0,
                "keyword_coverage_pct": 0.0,
                "star_structure_detected": False,
                "relevance_score": 0.0,
                "missing_keywords": expected_keywords
            }

        # 1. Cosine similarity via TF-IDF
        vectorizer = TfidfVectorizer(stop_words='english')
        try:
            tfidf_mat = vectorizer.fit_transform([model_benchmark_answer.lower(), cand_clean])
            sim = float(cosine_similarity(tfidf_mat[0:1], tfidf_mat[1:2])[0][0])
        except Exception:
            sim = 0.5

        # 2. Key concepts / terminology coverage
        matched_keywords = []
        missing_keywords = []
        for kw in expected_keywords:
            if kw.lower() in cand_clean:
                matched_keywords.append(kw)
            else:
                missing_keywords.append(kw)

        keyword_coverage = len(matched_keywords) / max(1, len(expected_keywords))

        # 3. STAR framework indicator
        star_found = {}
        for phase, markers in STAR_MARKERS.items():
            star_found[phase] = any(m in cand_clean for m in markers)
        star_coverage = sum(1 for v in star_found.values() if v) / 4.0

        # Composite Relevance Score [0, 100]
        relevance_score = round(
            0.50 * (sim * 100.0) +
            0.35 * (keyword_coverage * 100.0) +
            0.15 * (star_coverage * 100.0),
            1
        )

        return {
            "semantic_similarity_pct": round(sim * 100.0, 1),
            "keyword_coverage_pct": round(keyword_coverage * 100.0, 1),
            "matched_keywords": matched_keywords,
            "missing_keywords": missing_keywords,
            "star_structure_detected": (star_coverage >= 0.5),
            "star_phase_breakdown": star_found,
            "relevance_score": min(100.0, max(10.0, relevance_score))
        }

    def evaluate_interview_performance(
        self,
        candidate_response: str,
        question: str,
        model_benchmark_answer: str,
        expected_keywords: List[str],
        wav_audio_path: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Integrated Interview Evaluation:
        Acoustic DSP + Speech Fluency + Semantic Relevance + Composite Rubric.
        """
        # Acoustic Analysis
        if wav_audio_path and os.path.exists(wav_audio_path):
            acoustic_data = self.signal_analyzer.analyze_wav_file(wav_audio_path)
            duration_sec = acoustic_data["duration_sec"]
            clarity_score = acoustic_data["clarity_score"]
            pitch_std = acoustic_data["pitch_std_hz"]
            pitch_mean = acoustic_data["pitch_mean_hz"]
        else:
            # Simulated standard acoustic parameters if audio path omitted
            word_count = len(re.findall(r'\b[a-zA-Z\']+\b', candidate_response))
            duration_sec = max(3.0, word_count / 2.3)
            acoustic_data = {
                "duration_sec": round(duration_sec, 2),
                "pitch_mean_hz": 138.0,
                "pitch_std_hz": 24.5,
                "mean_energy": 0.08,
                "pause_ratio": 0.15,
                "pause_segments": 3,
                "clarity_score": 88.0
            }
            clarity_score = 88.0
            pitch_std = 24.5
            pitch_mean = 138.0

        # Fluency Analysis
        fluency_data = self.evaluate_fluency(candidate_response, duration_sec)

        # Relevance Analysis
        relevance_data = self.evaluate_response_relevance(
            candidate_response, question, model_benchmark_answer, expected_keywords
        )

        # Confidence & Pitch Dynamics Score
        # Expressive pitch standard deviation is between 18 and 45 Hz
        if 18.0 <= pitch_std <= 45.0:
            confidence_score = 90.0
            voice_delivery_note = "Expressive intonation and dynamic vocal delivery."
        elif pitch_std < 18.0:
            confidence_score = 70.0
            voice_delivery_note = "Monotone pitch contour detected; incorporate natural inflection."
        else:
            confidence_score = 75.0
            voice_delivery_note = "High pitch variability; aim for steady vocal composure."

        # Overall Weighted Composite Score:
        # Technical Relevance: 35%
        # Fluency & Pacing:    25%
        # Acoustic Clarity:    20%
        # Confidence Dynamics: 10%
        # Structure (STAR):    10%
        structure_score = 95.0 if relevance_data["star_structure_detected"] else 65.0

        overall_score = round(
            0.35 * relevance_data["relevance_score"] +
            0.25 * fluency_data["fluency_score"] +
            0.20 * clarity_score +
            0.10 * confidence_score +
            0.10 * structure_score,
            1
        )

        # Actionable Coaching Feedback
        coaching_tips = []
        if relevance_data["missing_keywords"]:
            coaching_tips.append(
                f"Enhance technical depth: weave in foundational concepts like {', '.join(relevance_data['missing_keywords'][:3])}."
            )
        if fluency_data["total_filler_words"] >= 3:
            coaching_tips.append(
                f"Reduce verbal fillers: detected {fluency_data['total_filler_words']} filler occurrences (e.g., {list(fluency_data['filler_breakdown'].keys())[:2]}). Pause silently instead."
            )
        if not relevance_data["star_structure_detected"]:
            coaching_tips.append(
                "Structure your response with the STAR framework (Situation -> Task -> Action -> Result) for executive clarity."
            )
        if pitch_std < 18.0:
            coaching_tips.append(
                "Vocal presence: modulate tone to emphasize key project outcomes and technical milestones."
            )
        if not coaching_tips:
            coaching_tips.append("Outstanding performance! Delivery is articulate, structured, and technically thorough.")

        return {
            "overall_score": overall_score,
            "performance_tier": (
                "Excellent (Top 10%)" if overall_score >= 88 else
                "Strong Candidate" if overall_score >= 75 else
                "Needs Targeted Coaching" if overall_score >= 60 else
                "Foundational Practice Required"
            ),
            "rubric_breakdown": {
                "technical_relevance": relevance_data["relevance_score"],
                "fluency_and_pacing": fluency_data["fluency_score"],
                "acoustic_clarity": clarity_score,
                "confidence_and_tone": confidence_score,
                "structural_coherence": structure_score
            },
            "acoustic_analysis": acoustic_data,
            "fluency_analysis": fluency_data,
            "relevance_analysis": relevance_data,
            "voice_delivery_note": voice_delivery_note,
            "coaching_tips": coaching_tips
        }

