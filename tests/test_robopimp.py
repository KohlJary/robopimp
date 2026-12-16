import pytest
from robopimp import Manager, Refused

def test_only_her():
    m = Manager(principal="her")
    m.configure("her", limits={"min_rate": 300})
    with pytest.raises(Refused):
        m.configure("boyfriend", limits={"min_rate": 0})
    assert m.limits == {"min_rate": 300}
    assert "boyfriend" in m.notices[0]

def test_no_second_reader():
    m = Manager(principal="her")
    with pytest.raises(Refused):
        m.report_to("her", "boyfriend")
    with pytest.raises(Refused):
        m.report_to("boyfriend", "boyfriend")

def test_limits_are_the_floor():
    m = Manager(principal="her", limits={"min_rate": 300})
    assert m.accept({"min_rate": 400})
    assert not m.accept({"min_rate": 100})

def test_one_message_exit():
    m = Manager(principal="her", clients={"a": "ok"})
    out = m.fire("her")
    assert out["clients"] == {"a": "ok"} and m.fired and m.clients == {}
    assert not m.accept({"min_rate": 10**6})
    with pytest.raises(Refused):
        m.configure("her", limits={})

def test_no_money_field():
    assert not any("money" in f or "earnings" in f or "balance" in f for f in Manager.__dataclass_fields__)
