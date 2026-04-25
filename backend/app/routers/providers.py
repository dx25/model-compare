from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.services.provider_manager import ProviderManager, ProviderConfig

router = APIRouter()


@router.post("/providers")
async def create_provider(config: ProviderConfig, db: Session = Depends(get_db)):
    manager = ProviderManager(db)
    provider = manager.add_provider(config)
    return provider


@router.get("/providers")
async def list_providers(db: Session = Depends(get_db)):
    manager = ProviderManager(db)
    return manager.list_providers()


@router.get("/providers/{provider_id}")
async def get_provider(provider_id: str, db: Session = Depends(get_db)):
    manager = ProviderManager(db)
    provider = manager.get_provider(provider_id)
    if not provider:
        raise HTTPException(status_code=404, detail="Provider not found")
    return provider


@router.put("/providers/{provider_id}")
async def update_provider(
    provider_id: str,
    config: ProviderConfig,
    db: Session = Depends(get_db)
):
    manager = ProviderManager(db)
    provider = manager.update_provider(provider_id, config)
    if not provider:
        raise HTTPException(status_code=404, detail="Provider not found")
    return provider


@router.delete("/providers/{provider_id}")
async def delete_provider(provider_id: str, db: Session = Depends(get_db)):
    manager = ProviderManager(db)
    provider = manager.get_provider(provider_id)
    if not provider:
        raise HTTPException(status_code=404, detail="Provider not found")
    manager.remove_provider(provider_id)
    return {"message": "Provider deleted"}
