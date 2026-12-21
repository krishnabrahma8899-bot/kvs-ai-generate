"""Mock provider: bina API key ke test karne ke liye.
Idea ko scene beats mein todkar taiyaar scene list deta hai.
Asli quality ke liye .env mein ANTHROPIC_API_KEY bharo, Claude chalega."""
from app.providers.script.base import ScriptProvider
from app.schemas.script import Scene, ScriptRequest, ScriptResponse

CAMERA = ["slow push-in", "wide aerial dolly", "tracking shot from the side",
          "low angle hero shot", "over-the-shoulder close-up", "slow orbit around subject"]
MOODS = ["mysterious", "tense", "emotional", "epic", "hopeful", "triumphant"]
BEATS_EN = [
    ("The Opening", "We see the world of the story for the first time.", "Every legend begins with a single step."),
    ("The Call", "The hero faces the problem that changes everything.", "There is no going back now."),
    ("The Journey", "The hero travels toward danger, doubt growing.", "Whatever waits ahead, I will face it."),
    ("The Trial", "The hardest test arrives; the hero nearly falls.", "I will not break. Not today."),
    ("The Turning Point", "A hidden truth changes the hero's path.", "So this is what it was always about."),
    ("The Climax", "The final confrontation, everything at stake.", "This ends now."),
    ("The Resolution", "Peace returns, changed forever.", "The story will be remembered."),
]
BEATS_HI = [
    ("Shuruaat", "Kahani ki duniya pehli baar dikhti hai.", "Har kahani ek kadam se shuru hoti hai."),
    ("Bulawa", "Hero ke saamne woh mushkil aati hai jo sab badal deti hai.", "Ab peeche hatne ka koi raasta nahi."),
    ("Safar", "Hero khatre ki taraf badhta hai, shak badhta jata hai.", "Aage jo bhi ho, main saamna karunga."),
    ("Pariksha", "Sabse kathin imtihaan aata hai; hero girne wala hota hai.", "Main tootunga nahi. Aaj nahi."),
    ("Mod", "Ek chhupa sach hero ka raasta badal deta hai.", "Toh asal baat ye thi."),
    ("Aakhri Takraav", "Aakhri ladai, sab kuch daav par hai.", "Ye ab khatam hoga."),
    ("Anjaam", "Shanti lautti hai, sab badal chuka hai.", "Ye kahani yaad rakhi jayegi."),
]


class MockScriptProvider(ScriptProvider):
    name = "mock"

    def generate(self, request: ScriptRequest) -> ScriptResponse:
        beats = BEATS_HI if request.language == "hi" else BEATS_EN
        scenes = []
        for i in range(request.scene_count):
            title, beat, dialogue = beats[i % len(beats)]
            act = i // len(beats) + 1
            if act > 1:
                title = f"{title} (Part {act})"
            scenes.append(Scene(
                scene_number=i + 1,
                title=title,
                visual_prompt=(
                    f"{request.style}, cinematic 16:9 film still, photorealistic, "
                    f"dramatic lighting, detailed environment. Story: {request.idea}. "
                    f"Scene beat: {beat} No text, no watermark."
                ),
                dialogue=dialogue,
                speaker="Narrator",
                camera_move=CAMERA[i % len(CAMERA)],
                mood=MOODS[i % len(MOODS)],
                location="",
                duration_seconds=request.scene_duration_seconds,
            ))
        title = request.idea.strip().split(".")[0][:60] or "Untitled Film"
        return ScriptResponse(title=title, language=request.language, provider=self.name, scenes=scenes)
