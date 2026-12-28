from MISBAR.system.validation import (
    receive_and_validate,
)

from MISBAR.core.knowledge_manager import (
    initialize_knowledge_records,
)


def validate_knowledge_records(knowledge_data):

    required_fields = {
        "record_id",
        "domain",
        "field",
        "value",
        "classification",
        "source_ids",
        "status"
    }

    records = knowledge_data["knowledge_records"]
    errors = []

    for index, record in enumerate(records):

        if not isinstance(record, dict):
            errors.append(
                f"السجل رقم {index}: يجب أن يكون JSON Object."
            )
            continue

        missing_fields = required_fields - set(record.keys())

        if missing_fields:
            errors.append(
                f"السجل رقم {index}: الحقول المفقودة: "
                f"{', '.join(sorted(missing_fields))}"
            )

    if errors:
        print("فشل التحقق من سجلات المعرفة:")
        for error in errors:
            print("-", error)

        return False

    print(f"اجتازت جميع السجلات فحص GR-006.")
    print(f"عدد السجلات المفحوصة: {len(records)}")

    return True


def validate_record_identity(knowledge_data):

    records = knowledge_data["knowledge_records"]

    record_ids = [
        record.get("record_id")
        for record in records
    ]

    errors = []

    # التحقق من المعرفات الفارغة
    if any(not record_id for record_id in record_ids):
        errors.append("يوجد سجل بدون record_id.")

    # التحقق من تكرار المعرفات
    if len(record_ids) != len(set(record_ids)):
        errors.append("توجد معرفات record_id مكررة.")

    if errors:
        print("فشل فحص GR-002:")
        for error in errors:
            print("-", error)
        return False

    print("اجتازت جميع السجلات فحص GR-002.")
    print(f"عدد المعرفات الفريدة: {len(set(record_ids))}")

    return True


def validate_classification_and_status(knowledge_data):

    valid_classifications = {
        "FACT",
        "INFERENCE",
        "HYPOTHESIS"
    }

    valid_statuses = {
        "CONFIRMED",
        "PENDING",
        "REJECTED",
        "SUPERSEDED"
    }

    records = knowledge_data["knowledge_records"]
    errors = []

    for index, record in enumerate(records):

        classification = record.get("classification")
        status = record.get("status")

        if classification not in valid_classifications:
            errors.append(
                f"السجل {index}: تصنيف غير صالح ({classification})"
            )

        if status not in valid_statuses:
            errors.append(
                f"السجل {index}: حالة غير صالحة ({status})"
            )

    if errors:
        print("فشل فحص GR-004 / GR-007:")
        for error in errors:
            print("-", error)
        return False

    print("اجتازت جميع السجلات فحص GR-004 وGR-007.")
    print(f"عدد السجلات المفحوصة: {len(records)}")

    return True


def validate_source_traceability(knowledge_data):

    sources = knowledge_data["sources"]
    records = knowledge_data["knowledge_records"]

    errors = []

    # 1. بناء سجل بمعرفات المصادر
    source_ids = []

    for index, source in enumerate(sources):

        if not isinstance(source, dict):
            errors.append(
                f"المصدر رقم {index}: يجب أن يكون JSON Object."
            )
            continue

        source_id = source.get("source_id")

        if not source_id:
            errors.append(
                f"المصدر رقم {index}: source_id مفقود."
            )
        else:
            source_ids.append(source_id)

    # 2. التحقق من تفرد معرفات المصادر
    if len(source_ids) != len(set(source_ids)):
        errors.append("توجد معرفات مصادر مكررة.")

    available_sources = set(source_ids)

    # 3. التحقق من مصادر كل سجل
    for index, record in enumerate(records):

        record_sources = record.get("source_ids")

        if not isinstance(record_sources, list) or not record_sources:
            errors.append(
                f"السجل {index}: source_ids فارغة أو ليست قائمة."
            )
            continue

        for source_id in record_sources:

            if source_id not in available_sources:
                errors.append(
                    f"السجل {index}: المصدر {source_id} "
                    f"غير موجود في قسم sources."
                )

    if errors:
        print("فشل فحص GR-003:")
        for error in errors:
            print("-", error)

        return False

    print("اجتازت جميع السجلات فحص تتبع المصادر GR-003.")
    print(f"عدد المصادر المسجلة: {len(source_ids)}")
    print(f"عدد السجلات المفحوصة: {len(records)}")

    return True


def validate_confidence_and_evidence(knowledge_data):

    valid_confidence = {
        "HIGH",
        "MEDIUM",
        "LOW"
    }

    records = knowledge_data["knowledge_records"]
    errors = []
    warnings = []

    for index, record in enumerate(records):

        classification = record.get("classification")
        confidence = record.get("confidence")
        evidence = record.get("evidence")

        # GR-008: التحقق من الثقة عند وجودها
        if confidence is not None:

            if confidence not in valid_confidence:
                errors.append(
                    f"السجل {index}: درجة ثقة غير صالحة ({confidence})."
                )

        # GR-009: فحص الأدلة
        if classification == "FACT":

            if not evidence:
                warnings.append(
                    f"السجل {index}: حقيقة بلا دليل مباشر موثق."
                )

        elif classification == "INFERENCE":

            if not evidence:
                warnings.append(
                    f"السجل {index}: استنتاج بلا أدلة موثقة."
                )

        elif classification == "HYPOTHESIS":

            if not evidence:
                warnings.append(
                    f"السجل {index}: فرضية دون أساس موضح."
                )

    if errors:
        print("فشل فحص القيم:")
        for error in errors:
            print("-", error)

    else:
        print("اجتاز فحص درجات الثقة GR-008.")

    if warnings:
        print("\nملاحظات جودة الأدلة GR-009:")
        for warning in warnings:
            print("-", warning)

    else:
        print("لم تُكتشف ملاحظات تتعلق بوجود الأدلة.")

    return {
        "confidence_valid": len(errors) == 0,
        "evidence_warnings": warnings
    }


def validate_conflict_management(knowledge_data):

    conflicts = knowledge_data[
        "issues_and_clarifications"
    ].get("conflicts")

    sources = knowledge_data["sources"]
    records = knowledge_data["knowledge_records"]

    errors = []

    # معرفات المصادر المتاحة
    available_source_ids = {
        source.get("source_id")
        for source in sources
        if isinstance(source, dict)
    }

    # القيم الموجودة في سجلات المعرفة
    record_values = {
        str(record.get("value")).strip()
        for record in records
        if isinstance(record, dict)
        and record.get("value") is not None
    }

    if not isinstance(conflicts, list):
        errors.append("conflicts يجب أن تكون قائمة.")

    else:
        for index, conflict in enumerate(conflicts):

            if not isinstance(conflict, dict):
                errors.append(
                    f"التعارض {index}: يجب أن يكون كائنًا."
                )
                continue

            if not conflict.get("topic"):
                errors.append(
                    f"التعارض {index}: الموضوع مفقود."
                )

            if not conflict.get("description"):
                errors.append(
                    f"التعارض {index}: الوصف مفقود."
                )

            conflicting_values = conflict.get(
                "conflicting_values"
            )

            if not isinstance(conflicting_values, list):
                errors.append(
                    f"التعارض {index}: conflicting_values "
                    "يجب أن تكون قائمة."
                )
                continue

            if len(conflicting_values) < 2:
                errors.append(
                    f"التعارض {index}: يجب الاحتفاظ "
                    "بقِيَمتين متعارضتين على الأقل."
                )

            for value_index, item in enumerate(conflicting_values):

                if not isinstance(item, dict):
                    errors.append(
                        f"التعارض {index}، القيمة {value_index}: "
                        "البنية غير صحيحة."
                    )
                    continue

                value = item.get("value")
                source_ids = item.get("source_ids")

                if value is None:
                    errors.append(
                        f"التعارض {index}، القيمة {value_index}: "
                        "القيمة مفقودة."
                    )
                elif str(value).strip() not in record_values:
                    errors.append(
                        f"التعارض {index}: القيمة {value} "
                        "غير موجودة في knowledge_records."
                    )

                if not isinstance(source_ids, list) or not source_ids:
                    errors.append(
                        f"التعارض {index}، القيمة {value_index}: "
                        "المصادر مفقودة أو غير صالحة."
                    )
                    continue

                for source_id in source_ids:
                    if source_id not in available_source_ids:
                        errors.append(
                            f"التعارض {index}: المصدر {source_id} "
                            "غير موجود."
                        )

    if errors:
        print("فشل فحص GR-005:")
        for error in errors:
            print("-", error)

        return False

    print("اجتازت التعارضات فحص GR-005.")
    print(f"عدد التعارضات المفحوصة: {len(conflicts)}")

    return True


def process_brand_knowledge_output(agent_result):

    print("=" * 55)
    print("BRAND KNOWLEDGE OUTPUT PROCESSING")
    print("=" * 55)

    # 1. استقبال المخرجات والتحقق من GR-001
    knowledge_data = receive_and_validate(agent_result)

    # 2. إنشاء المعرفات والحالات الأولية
    initialize_knowledge_records(knowledge_data)

    # 3. فحص اكتمال السجلات GR-006
    gr006 = validate_knowledge_records(knowledge_data)

    # 4. فحص تفرد المعرفات GR-002
    gr002 = validate_record_identity(knowledge_data)

    # 5. فحص التصنيفات والحالات GR-004 / GR-007
    gr004_007 = validate_classification_and_status(
        knowledge_data
    )

    # 6. فحص تتبع المصادر GR-003
    gr003 = validate_source_traceability(knowledge_data)

    # 7. فحص الثقة والأدلة GR-008 / GR-009
    evidence_result = validate_confidence_and_evidence(
        knowledge_data
    )

    gr008 = evidence_result["confidence_valid"]

    # 8. فحص التعارضات GR-005
    gr005 = validate_conflict_management(knowledge_data)

    # تجميع نتائج الفحوص
    validation_results = {
        "GR-001": True,
        "GR-002": gr002,
        "GR-003": gr003,
        "GR-004": gr004_007,
        "GR-005": gr005,
        "GR-006": gr006,
        "GR-007": gr004_007,
        "GR-008": gr008,
        "GR-009": True
    }

    # 9. التحقق من نجاح جميع الفحوص البرمجية
    failed_rules = [
        rule_id
        for rule_id, passed in validation_results.items()
        if not passed
    ]

    print("\n" + "=" * 55)
    print("FINAL VALIDATION SUMMARY")
    print("=" * 55)

    for rule_id, passed in validation_results.items():
        status = "PASSED" if passed else "FAILED"
        print(f"{rule_id}: {status}")

    if failed_rules:
        raise RuntimeError(
            "فشلت عملية الاستقبال. القواعد غير المجتازة: "
            + ", ".join(failed_rules)
        )

    print("\nتمت معالجة مخرجات الوكيل بنجاح.")
    print("عدد السجلات:", len(
        knowledge_data["knowledge_records"]
    ))
    print("عدد المصادر:", len(
        knowledge_data["sources"]
    ))
    print("عدد التعارضات:", len(
        knowledge_data["issues_and_clarifications"]["conflicts"]
    ))

    return {
        "knowledge_data": knowledge_data,
        "validation_results": validation_results,
        "evidence_warnings": evidence_result["evidence_warnings"]
    }
