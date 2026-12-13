from unittest.mock import Mock

from BusinessLogic.vwappiercing_options.Logic.piercing_engine import (
    Mode,
    STATE_SEEK_PIERCING,
    STATE_SEEK_RECLAIM,
    STATE_SEEK_CONFIRM_ENTRY,
    VwapPiercingEngine,
    _DirectionState,
)
from DataTypes.defines import CLOSE_PRICE, HIGH_PRICE, LOW_PRICE, OPEN_PRICE, VWAP


def _piercing_candle():
    return {
        OPEN_PRICE: 90.0,
        HIGH_PRICE: 111.0,
        LOW_PRICE: 89.0,
        CLOSE_PRICE: 110.0,
        VWAP: 100.0,
    }


def _engine():
    engine = object.__new__(VwapPiercingEngine)
    engine.mode = Mode.BACKTEST
    engine.session_date_str = "2026-11-05"
    engine.piercing_start_time = "09:35:00"
    engine.candle_interval_minutes = 5
    engine.last_candle_data = None
    engine.log_fn = Mock()
    return engine


def test_buy_setup_resets_when_vwap_rises_above_piercing_high():
    engine = _engine()
    direction = _DirectionState("BUY")
    direction.state = STATE_SEEK_RECLAIM
    direction.piercing_candle = _piercing_candle()

    assert engine._VwapPiercingEngine__check_piercing_vwap_invalidation(direction, 111.01)

    assert direction.state == STATE_SEEK_PIERCING
    assert direction.piercing_candle is None


def test_sell_setup_resets_when_vwap_falls_below_piercing_low():
    engine = _engine()
    direction = _DirectionState("SELL")
    direction.state = STATE_SEEK_RECLAIM
    direction.piercing_candle = _piercing_candle()

    assert engine._VwapPiercingEngine__check_piercing_vwap_invalidation(direction, 88.99)

    assert direction.state == STATE_SEEK_PIERCING
    assert direction.piercing_candle is None


def test_setup_resets_if_vwap_invalidates_piercing_while_waiting_for_entry():
    engine = _engine()
    direction = _DirectionState("BUY")
    direction.state = STATE_SEEK_CONFIRM_ENTRY
    direction.piercing_candle = _piercing_candle()
    direction.reclaim_candle = _piercing_candle()

    assert engine._VwapPiercingEngine__check_piercing_vwap_invalidation(direction, 111.01)

    assert direction.state == STATE_SEEK_PIERCING
    assert direction.piercing_candle is None
    assert direction.reclaim_candle is None


def test_vwap_equal_to_piercing_boundary_does_not_invalidate_setup():
    engine = _engine()
    buy = _DirectionState("BUY")
    buy.state = STATE_SEEK_RECLAIM
    buy.piercing_candle = _piercing_candle()
    sell = _DirectionState("SELL")
    sell.state = STATE_SEEK_RECLAIM
    sell.piercing_candle = _piercing_candle()

    assert not engine._VwapPiercingEngine__check_piercing_vwap_invalidation(buy, 111.0)
    assert not engine._VwapPiercingEngine__check_piercing_vwap_invalidation(sell, 89.0)
    assert buy.state == STATE_SEEK_RECLAIM
    assert sell.state == STATE_SEEK_RECLAIM


def test_piercing_seeking_starts_on_0935_candle_not_0930_candle():
    engine = _engine()
    before_window = _DirectionState("BUY")
    at_window = _DirectionState("BUY")

    engine._VwapPiercingEngine__check_seek_piercing(
        before_window, _piercing_candle(), "2026-11-05 09:30:00")
    engine._VwapPiercingEngine__check_seek_piercing(
        at_window, _piercing_candle(), "2026-11-05 09:35:00")

    assert before_window.state == STATE_SEEK_PIERCING
    assert at_window.state == STATE_SEEK_RECLAIM
    assert at_window.piercing_candle[OPEN_PRICE] == 90.0
