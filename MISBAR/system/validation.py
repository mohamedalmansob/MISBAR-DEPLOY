import json


REQUIRED_STRUCTURE = {
    "metadata": dict,
    "brand_profile": dict,
    "brand_identity": dict,
    "products_and_services": list,
    "audience_information": list,
    "market_information": list,
    "goals_and_objectives": list,
    "knowledge_records": list,
    "issues_and_clarifications": dict,
    "sources": list,
    "extensions": dict,
}


def extract_agent_text(agent_result):
    """
    استخراج النص النهائي من نتيجة LangChain Agent.
    """

    # إذا كانت النتيجة من create_agent
    if isinstance(agent_result, dict) and "messages" in agent_result:
        messages = agent_result["messages"]

        if not messages:
            raise ValueError("لم يُرجع الوكيل أي رسائل.")

        content = messages[-1].content

    # إذا كانت النتيجة رسالة LangChain مباشرة
    elif hasattr(agent_result, "content"):
        content = agent_result.content

    else:
        content = agent_result

    # المحتوى قد يكون نصًا أو قائمة من Content Blocks
    if isinstance(content, str):
        return content

    if isinstance(content, list):
        text_parts = []

        for block in content:
            if isinstance(block, str):
                text_parts.append(block)

            elif isinstance(block, dict) and "text" in block:
                text_parts.append(block["text"])

            elif hasattr(block, "text"):
                text_parts.append(block.text)

        if not text_parts:
            raise ValueError("لم أتمكن من استخراج نص من مخرجات الوكيل.")

        return "\n".join(text_parts)

    raise TypeError("نوع مخرجات الوكيل غير مدعوم.")


def receive_and_validate(agent_result):
    """
    استقبال مخرجات الوكيل وتحويلها إلى JSON،
    ثم التحقق من سلامة الهيكل وفق GR-001.
    """

    # 1. استخراج النص
    raw_text = extract_agent_text(agent_result).strip()

    # 2. إزالة Markdown Code Fences إن وجدت
    if raw_text.startswith("```"):
        lines = raw_text.splitlines()

        if lines[-1].strip() == "```":
            raw_text = "\n".join(lines[1:-1]).strip()

    # 3. تحليل JSON
    try:
        start = raw_text.find("{")

        if start == -1:
            raise ValueError("لم يتم العثور على كائن JSON في المخرجات.")

        knowledge_data, end = json.JSONDecoder().raw_decode(
            raw_text[start:]
        )

        if raw_text[start + end:].strip():
            raise ValueError("توجد محتويات إضافية بعد كائن JSON.")

    except json.JSONDecodeError as error:
        raise ValueError(
            f"مخرجات الوكيل ليست JSON صالحًا: {error}"
        )

    # 4. التأكد من أن الجذر كائن
    if not isinstance(knowledge_data, dict):
        raise TypeError("يجب أن يكون جذر قاعدة المعرفة JSON Object.")

    # 5. التحقق من الأقسام الأساسية وأنواعها
    errors = []

    for section, expected_type in REQUIRED_STRUCTURE.items():

        if section not in knowledge_data:
            errors.append(f"القسم الأساسي مفقود: {section}")
            continue

        if not isinstance(knowledge_data[section], expected_type):
            errors.append(
                f"نوع بيانات القسم {section} غير صحيح. "
                f"المتوقع: {expected_type.__name__}"
            )

    if errors:
        raise ValueError(
            "فشل التحقق البنيوي:\n- " + "\n- ".join(errors)
        )

    print("تم استقبال مخرجات الوكيل بنجاح.")
    print("JSON صالح والهيكل الأساسي سليم.")

    return knowledge_data
