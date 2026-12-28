
import json
import uuid
from pathlib import Path
from datetime import datetime, timezone

MISBAR_DIR = Path(__file__).resolve().parents[1]
BRANDS_DIR = MISBAR_DIR / "brands"


def create_brand(brand_id):
    brand_dir = BRANDS_DIR / brand_id

    folders = [
        "user_input/uploaded_files",
        "processed_files",
        "knowledge_base",
        "agent_outputs/brand_knowledge",
        "agent_outputs/knowledge_quality",
        "system_validation",
        "history"
    ]

    for folder in folders:
        (brand_dir / folder).mkdir(parents=True, exist_ok=True)

    return brand_dir


def save_json(data, file_path):
    file_path = Path(file_path)
    file_path.parent.mkdir(parents=True, exist_ok=True)

    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    return file_path


def load_json(file_path):
    file_path = Path(file_path)

    if not file_path.exists():
        return None

    with open(file_path, "r", encoding="utf-8") as f:
        return json.load(f)


def save_user_input(brand_id, data):
    brand_dir = create_brand(brand_id)

    data["updated_at"] = datetime.now(timezone.utc).isoformat()

    return save_json(
        data,
        brand_dir / "user_input" / "brand_data.json"
    )



def initialize_knowledge_records(knowledge_data):

    records = knowledge_data["knowledge_records"]

    for record in records:

        # إنشاء معرف فريد إذا لم يكن موجودًا
        if not record.get("record_id"):
            record["record_id"] = f"KR-{uuid.uuid4().hex[:12].upper()}"

        # الحالة الأولية للسجل
        if not record.get("status"):
            record["status"] = "PENDING"

    print("تم إنشاء معرفات السجلات وإضافة الحالات الأولية.")
    print(f"عدد السجلات المعالجة: {len(records)}")

    return knowledge_data
