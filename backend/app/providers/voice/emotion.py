"""Emotion settings: scene ke mood se awaaz ka bhaav."""
MOOD_TO_EMOTION = {
    "mysterious": "whisper", "tense": "fearful", "emotional": "sad",
    "epic": "epic", "hopeful": "happy", "triumphant": "happy",
    "dark": "whisper", "angry": "angry", "sad": "sad", "happy": "happy",
}

# ElevenLabs voice_settings har emotion ke liye
ELEVENLABS_SETTINGS = {
    "neutral": {"stability": 0.5, "similarity_boost": 0.75, "style": 0.0},
    "happy": {"stability": 0.35, "similarity_boost": 0.75, "style": 0.6},
    "sad": {"stability": 0.65, "similarity_boost": 0.8, "style": 0.4},
    "angry": {"stability": 0.25, "similarity_boost": 0.7, "style": 0.9},
    "fearful": {"stability": 0.3, "similarity_boost": 0.7, "style": 0.7},
    "epic": {"stability": 0.4, "similarity_boost": 0.85, "style": 0.8},
    "whisper": {"stability": 0.7, "similarity_boost": 0.85, "style": 0.3},
}

# Mock awaaz mein pitch/tempo ka farq
MOCK_TONE = {
    "neutral": (1.0, 1.0), "happy": (1.25, 1.15), "sad": (0.8, 0.8),
    "angry": (0.9, 1.3), "fearful": (1.35, 1.25), "epic": (0.85, 0.95),
    "whisper": (1.1, 0.75),
}


def resolve_emotion(emotion: str, scene_mood: str) -> str:
    if emotion and emotion != "auto":
        return emotion
    return MOOD_TO_EMOTION.get((scene_mood or "").lower(), "neutral")
