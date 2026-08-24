import pytest
from app.adapters.benefits_register import parse_xml_records
from app.services.deduplication import deduplicate_residents

def test_parse_xml_single_record():
    xml_str = """
    <record>
        <reference>NO/2019/4234</reference>
        <full_name>DELGADO, Maria</full_name>
        <benefit_code>HSP-B</benefit_code>
    </record>
    """
    records = parse_xml_records(xml_str)
    assert len(records) == 1
    assert records[0]["reference"] == "NO/2019/4234"
    assert records[0]["full_name"] == "DELGADO, Maria"
    assert records[0]["benefit_code"] == "HSP-B"

def test_parse_xml_records_list():
    xml_str = """
    <records>
        <record>
            <reference>NO/2019/4234</reference>
            <benefit_code>HSP-B</benefit_code>
        </record>
        <record>
            <reference>NO/2021/8821</reference>
            <benefit_code>MED-A</benefit_code>
        </record>
    </records>
    """
    records = parse_xml_records(xml_str)
    assert len(records) == 2
    assert records[0]["reference"] == "NO/2019/4234"
    assert records[1]["reference"] == "NO/2021/8821"

def test_deduplicate_residents():
    raw_page_data = [
        {"id": "R-10234", "first_name": "Maria", "last_name": "Delgado"},
        {"id": "R-10235", "first_name": "James", "last_name": "Wilson"},
        {"id": "R-10234", "first_name": "Maria", "last_name": "Delgado"}, # Duplicate record across pages
        {"id": "R-10236", "first_name": "Sarah", "last_name": "Connor"}
    ]
    deduped = deduplicate_residents(raw_page_data)
    assert len(deduped) == 3
    ids = [r["id"] for r in deduped]
    assert ids == ["R-10234", "R-10235", "R-10236"]
