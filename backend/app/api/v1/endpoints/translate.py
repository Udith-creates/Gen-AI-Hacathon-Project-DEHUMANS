from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import List, Optional
from app.core.dependencies import get_current_user
from app.models.user import User
from app.services.ai_service import TranslationService
import logging

logger = logging.getLogger(__name__)

router = APIRouter()

class TranslationRequest(BaseModel):
    text: str
    target_language: str
    source_language: Optional[str] = "auto"

class TranslationResponse(BaseModel):
    translated_text: str
    confidence: float
    source_language_detected: str
    target_language: str

class BatchTranslationRequest(BaseModel):
    texts: List[str]
    target_language: str
    source_language: Optional[str] = "auto"

class BatchTranslationResponse(BaseModel):
    translations: List[TranslationResponse]
    total_characters: int
    processing_time: float

@router.post("/translate", response_model=TranslationResponse)
async def translate_text(
    request: TranslationRequest,
    current_user: User = Depends(get_current_user)
):
    """
    Translate text to target language using Google Cloud Translation API
    """
    try:
        translation_service = TranslationService()
        
        # Validate target language
        supported_languages = [
            'hi', 'ta', 'te', 'bn', 'gu', 'kn', 'ml', 'mr', 'pa', 'or', 'as', 'en'
        ]
        
        if request.target_language not in supported_languages:
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported target language: {request.target_language}"
            )
        
        # If source and target are the same, return original text
        if request.source_language == request.target_language:
            return TranslationResponse(
                translated_text=request.text,
                confidence=1.0,
                source_language_detected=request.source_language,
                target_language=request.target_language
            )
        
        # Perform translation
        result = await translation_service.translate_text(
            text=request.text,
            target_language=request.target_language,
            source_language=request.source_language
        )
        
        return TranslationResponse(
            translated_text=result["translated_text"],
            confidence=result.get("confidence", 0.95),
            source_language_detected=result.get("detected_language", request.source_language),
            target_language=request.target_language
        )
        
    except Exception as e:
        logger.error(f"Translation error: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Translation failed: {str(e)}"
        )

@router.post("/translate/batch", response_model=BatchTranslationResponse)
async def translate_batch(
    request: BatchTranslationRequest,
    current_user: User = Depends(get_current_user)
):
    """
    Translate multiple texts in batch for better efficiency
    """
    try:
        translation_service = TranslationService()
        
        # Validate target language
        supported_languages = [
            'hi', 'ta', 'te', 'bn', 'gu', 'kn', 'ml', 'mr', 'pa', 'or', 'as', 'en'
        ]
        
        if request.target_language not in supported_languages:
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported target language: {request.target_language}"
            )
        
        import time
        start_time = time.time()
        
        translations = []
        total_characters = 0
        
        for text in request.texts:
            if not text.strip():
                translations.append(TranslationResponse(
                    translated_text="",
                    confidence=1.0,
                    source_language_detected=request.source_language or "en",
                    target_language=request.target_language
                ))
                continue
            
            total_characters += len(text)
            
            # Perform translation
            result = await translation_service.translate_text(
                text=text,
                target_language=request.target_language,
                source_language=request.source_language
            )
            
            translations.append(TranslationResponse(
                translated_text=result["translated_text"],
                confidence=result.get("confidence", 0.95),
                source_language_detected=result.get("detected_language", request.source_language),
                target_language=request.target_language
            ))
        
        processing_time = time.time() - start_time
        
        return BatchTranslationResponse(
            translations=translations,
            total_characters=total_characters,
            processing_time=processing_time
        )
        
    except Exception as e:
        logger.error(f"Batch translation error: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Batch translation failed: {str(e)}"
        )

@router.get("/languages")
async def get_supported_languages():
    """
    Get list of supported languages for translation
    """
    languages = [
        {"code": "en", "name": "English", "native_name": "English", "flag": "🇺🇸"},
        {"code": "hi", "name": "Hindi", "native_name": "हिन्दी", "flag": "🇮🇳"},
        {"code": "ta", "name": "Tamil", "native_name": "தமிழ்", "flag": "🇮🇳"},
        {"code": "te", "name": "Telugu", "native_name": "తెలుగు", "flag": "🇮🇳"},
        {"code": "bn", "name": "Bengali", "native_name": "বাংলা", "flag": "🇮🇳"},
        {"code": "gu", "name": "Gujarati", "native_name": "ગુજરાતી", "flag": "🇮🇳"},
        {"code": "kn", "name": "Kannada", "native_name": "ಕನ್ನಡ", "flag": "🇮🇳"},
        {"code": "ml", "name": "Malayalam", "native_name": "മലയാളം", "flag": "🇮🇳"},
        {"code": "mr", "name": "Marathi", "native_name": "मराठी", "flag": "🇮🇳"},
        {"code": "pa", "name": "Punjabi", "native_name": "ਪੰਜਾਬੀ", "flag": "🇮🇳"},
        {"code": "or", "name": "Odia", "native_name": "ଓଡ଼ିଆ", "flag": "🇮🇳"},
        {"code": "as", "name": "Assamese", "native_name": "অসমীয়া", "flag": "🇮🇳"},
    ]
    
    return {"languages": languages}

@router.post("/translate/document/{document_id}")
async def translate_document_analysis(
    document_id: str,
    target_language: str,
    current_user: User = Depends(get_current_user)
):
    """
    Translate a document's analysis results to target language
    """
    try:
        from app.services.document_service import DocumentService
        from app.services.analysis_service import AnalysisService
        
        document_service = DocumentService()
        analysis_service = AnalysisService()
        translation_service = TranslationService()
        
        # Get document and verify ownership
        document = await document_service.get_document(document_id, current_user.id)
        if not document:
            raise HTTPException(status_code=404, detail="Document not found")
        
        # Get analysis results
        analysis = await analysis_service.get_analysis(document_id)
        if not analysis:
            raise HTTPException(status_code=404, detail="Analysis not found")
        
        # Translate analysis fields
        translated_analysis = {
            "summary": await translation_service.translate_text(
                analysis.summary, target_language
            ),
            "key_clauses": [],
            "suggestions": []
        }
        
        # Translate clauses
        for clause in analysis.key_clauses:
            translated_clause = {
                "clause_type": clause.clause_type,
                "content": await translation_service.translate_text(
                    clause.content, target_language
                ),
                "analysis": await translation_service.translate_text(
                    clause.analysis, target_language
                ),
                "suggestions": await translation_service.translate_text(
                    clause.suggestions or "", target_language
                ) if clause.suggestions else None,
                "risk_level": clause.risk_level
            }
            translated_analysis["key_clauses"].append(translated_clause)
        
        # Translate suggestions
        for suggestion in analysis.suggestions:
            translated_suggestion = await translation_service.translate_text(
                suggestion, target_language
            )
            translated_analysis["suggestions"].append(translated_suggestion)
        
        return {
            "document_id": document_id,
            "target_language": target_language,
            "translated_analysis": translated_analysis
        }
        
    except Exception as e:
        logger.error(f"Document translation error: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Document translation failed: {str(e)}"
        )