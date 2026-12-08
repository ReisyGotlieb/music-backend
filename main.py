from typing import Literal
from services.suno_service import (
    add_instrumental,
    upload_cover as generate_instrumental_playback,
    get_generation_details,
    DEFAULT_TAGS,
    DEFAULT_NEGATIVE_TAGS,
)

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
# from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
# from starlette.background import BackgroundTask

# import os
import httpx

from services.suno_service import (
    add_instrumental,
    get_generation_details,
    DEFAULT_TAGS,
    DEFAULT_NEGATIVE_TAGS,
)

# from services.suno_mashup_service import (
#     generate_mashup,
#     get_mashup_details,
# )

from services.suno_cover_service import (
    generate_upload_cover,
    get_cover_generation_details,
    DEFAULT_COVER_STYLE,
    DEFAULT_COVER_NEGATIVE_TAGS,
    resolve_cover_style,
    REPLACEMENT_NEGATIVE_TAGS,
)

# from services.voice_service import router as voice_router
# from services.voice_cover_service import router as voice_cover_router
# from services.alignment_service import analyze_alignment
# from services.timing_service import create_timing_test_mix

from services.openai_service import analyze_song


app = FastAPI(
    title="Music Backend",
    version="2.2.2",
)

# app.include_router(voice_router)
# app.include_router(voice_cover_router)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# =====================================
# REQUEST MODELS
# =====================================

class InstrumentalRequest(BaseModel):
    upload_url: str

    title: str = "POC Song"

    tags: str = Field(
        default=DEFAULT_TAGS,
        max_length=1000,
        description="Positive style prompt for Suno",
    )

    negative_tags: str = Field(
        default=DEFAULT_NEGATIVE_TAGS,
        max_length=500,
        description="Elements Suno should avoid",
    )

    lyrics: str | None = Field(
        default=None,
        max_length=5000,
        description="Optional song lyrics",
    )


# class CoverRequest(BaseModel):
#     upload_url: str
#     title: str = "POC Cover"
#
#     style: str = (
#         "Professional studio instrumental accompaniment, "
#         "warm piano, expressive strings, gentle rhythmic drums, "
#         "faithful to the uploaded melody and musical phrasing, "
#         "preserve the original song structure and natural timing, "
#         "supportive arrangement with no competing lead melody"
#     )


# class AlignmentRequest(BaseModel):
#     vocal_url: str
#     instrumental_url: str


# class MashupRequest(BaseModel):
#     vocal_url: str
#     instrumental_url: str
#     title: str = "My Mashup"
#     lyrics: str | None = None


class UploadCoverRequest(BaseModel):
    upload_url: str

    title: str = "My Song"

    lyrics: str = Field(
        default="",
        max_length=5000,
    )

    style: str | None = Field(
        default=None,
        max_length=1000,
        description="Optional custom Cover style",
    )

    negative_tags: str | None = Field(
        default=None,
        max_length=500,
        description="Optional custom negative tags",
    )

    persona_id: str | None = None
    persona_model: str | None = None


# class TimingMixRequest(BaseModel):
#     vocal_url: str
#     instrumental_url: str
#
#     instrumental_delay_seconds: float = Field(
#         default=0.0,
#         ge=0.0,
#         le=15.0,
#         description=(
#             "Delay the instrumental in seconds. "
#             "The original vocal is never shifted."
#         ),
#     )
#
#     preview_duration_seconds: float = Field(
#         default=30.0,
#         ge=5.0,
#         le=180.0,
#         description=(
#             "Length of the diagnostic mix in seconds."
#         ),
#     )


class AnalyzeSongRequest(BaseModel):
    upload_url: str = Field(
        ...,
        description="Public HTTPS URL of an audio recording",
    )

class AutoSongRequest(BaseModel):
    upload_url: str
    title: str | None = None
    lyrics: str | None = Field(
        default=None,
        max_length=3000,
        description="Optional user-provided lyrics",
    )
    music_style: str = "default",
    voice_type: Literal["original", "child", "male"] = "original"


# =====================================
# HEALTH CHECK
# =====================================

@app.get("/")
def health():
    return {
        "status": "online",
        "service": "music-backend",
    }


# =====================================
# ADD INSTRUMENTAL
# =====================================

@app.post("/add-instrumental")
async def create_instrumental(
    request: InstrumentalRequest
):
    try:
        result = await generate_instrumental_playback(
            upload_url=request.upload_url,
            title=request.title,
        )

        return {
            "success": True,
            "data": result,
        }

    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e),
        )

    except httpx.HTTPStatusError as e:
        raise HTTPException(
            status_code=502,
            detail=e.response.text,
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e),
        )

# =====================================
# COVER (DISABLED)
# =====================================

# @app.post("/cover")
# async def create_cover(
#     request: CoverRequest
# ):
#     try:
#         result = await generate_upload_cover(
#             upload_url=request.upload_url,
#             title=request.title,
#         )
#
#         return {
#             "success": True,
#             "data": result,
#         }
#
#     except Exception as e:
#         raise HTTPException(
#             status_code=500,
#             detail=str(e),
#         )


# =====================================
# SONG STATUS
# =====================================

@app.get("/song-status/{task_id}")
async def song_status(task_id: str):
    try:
        result = await get_generation_details(
            task_id
        )

        return {
            "success": True,
            "data": result,
        }

    except httpx.HTTPStatusError as e:
        raise HTTPException(
            status_code=502,
            detail=e.response.text,
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e),
        )


# =====================================
# ALIGNMENT ANALYSIS (DISABLED)
# =====================================

# @app.post("/analyze-alignment")
# async def alignment_analysis(
#     request: AlignmentRequest
# ):
#     try:
#         result = await analyze_alignment(
#             vocal_url=request.vocal_url,
#             instrumental_url=request.instrumental_url,
#         )
#
#         return {
#             "success": True,
#             "data": result,
#         }
#
#     except Exception as e:
#         raise HTTPException(
#             status_code=500,
#             detail=str(e),
#         )


# =====================================
# TIMING MIX (DISABLED)
# =====================================

# @app.post("/test-timing-mix")
# async def test_timing_mix(
#     request: TimingMixRequest
# ):
#     try:
#         result = await create_timing_test_mix(
#             vocal_url=request.vocal_url,
#             instrumental_url=request.instrumental_url,
#             instrumental_delay_seconds=(
#                 request.instrumental_delay_seconds
#             ),
#             preview_duration_seconds=(
#                 request.preview_duration_seconds
#             ),
#         )
#
#         return FileResponse(
#             path=result["file_path"],
#             media_type="audio/wav",
#             filename="timing_test_mix.wav",
#             background=BackgroundTask(
#                 os.unlink,
#                 result["file_path"],
#             ),
#         )
#
#     except Exception as e:
#         raise HTTPException(
#             status_code=500,
#             detail=str(e),
#         )


# =====================================
# MASHUP (DISABLED)
# =====================================

# @app.post("/mashup")
# async def create_mashup(
#     request: MashupRequest
# ):
#     try:
#         return await generate_mashup(
#             vocal_url=request.vocal_url,
#             instrumental_url=request.instrumental_url,
#             title=request.title,
#             lyrics=request.lyrics,
#         )
#
#     except (ValueError, RuntimeError) as e:
#         raise HTTPException(
#             status_code=400,
#             detail=str(e),
#         )
#
#     except httpx.HTTPStatusError as e:
#         raise HTTPException(
#             status_code=502,
#             detail=e.response.text,
#         )


# @app.get("/mashup-details/{task_id}")
# async def mashup_details(task_id: str):
#     try:
#         return await get_mashup_details(
#             task_id
#         )
#
#     except httpx.HTTPStatusError as e:
#         raise HTTPException(
#             status_code=502,
#             detail=e.response.text,
#         )


# =====================================
# UPLOAD COVER
# =====================================

@app.post("/upload-cover")
async def upload_cover_endpoint(
    request: UploadCoverRequest
):
    try:
        result = await generate_upload_cover(
            upload_url=request.upload_url,
            title=request.title,
            lyrics=request.lyrics,
            style=(
                request.style
                if request.style is not None
                else DEFAULT_COVER_STYLE
            ),
            negative_tags=(
                request.negative_tags
                if request.negative_tags is not None
                else DEFAULT_COVER_NEGATIVE_TAGS
            ),
            persona_id=request.persona_id,
            persona_model=(
                request.persona_model or "voice_persona"
            ),
        )

        return result

    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e),
        )

    except httpx.HTTPStatusError as e:
        raise HTTPException(
            status_code=502,
            detail=e.response.text,
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e),
        )


# =====================================
# COVER GENERATION DETAILS
# =====================================

@app.get("/cover-generation-details/{task_id}")
async def cover_generation_details_endpoint(
    task_id: str
):
    try:
        result = await get_cover_generation_details(
            task_id=task_id
        )

        return result

    except httpx.HTTPStatusError as e:
        raise HTTPException(
            status_code=502,
            detail=e.response.text,
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e),
        )


# =====================================
# GPT SONG ANALYSIS
# =====================================

@app.post("/analyze-song")
async def analyze_song_endpoint(
    request: AnalyzeSongRequest
):
    try:
        result = await analyze_song(
            upload_url=request.upload_url
        )

        return {
            "success": True,
            "data": result,
        }

    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e),
        )

    except httpx.HTTPStatusError as e:
        raise HTTPException(
            status_code=502,
            detail=(
                f"External API error: "
                f"{e.response.status_code}"
            ),
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e),
        )


# =====================================
# CREATE SONG AUTO
# =====================================



@app.post("/create-song-auto")
async def create_song_auto(request: AutoSongRequest):
    try:
        user_lyrics = (request.lyrics or "").strip()

        if user_lyrics:
            # Use user lyrics, skip OpenAI transcription
            lyrics = user_lyrics
            title = (request.title or "").strip() or "My Song"

            analysis = {
                "title": title,
                "lyrics": lyrics,
                "tags": "",
                "negative_tags": "",
            }

        else:
            # Existing automatic OpenAI transcription
            analysis = await analyze_song(
                upload_url=request.upload_url
            )

            title = (
                (request.title or "").strip()
                or analysis["title"]
            )
            lyrics = analysis["lyrics"]

        selected_style = resolve_cover_style(
            request.music_style,
            request.voice_type
        )          

        style_weight = (
            0.0 if request.music_style == "default" else 0.35
        )

        result = await generate_upload_cover(
            upload_url=request.upload_url,
            title=title,
            style=selected_style,
            negative_tags=(
            DEFAULT_COVER_NEGATIVE_TAGS
                if request.voice_type == "original"
                else REPLACEMENT_NEGATIVE_TAGS
            ),
            lyrics=lyrics,
            style_weight=style_weight,
            voice_type=request.voice_type,
        )

        return {
            "success": True,
            "analysis": analysis,
            "generation": result,
        }

    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e),
        )

    except httpx.HTTPStatusError as e:
        raise HTTPException(
            status_code=502,
            detail=e.response.text,
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e),
        )

