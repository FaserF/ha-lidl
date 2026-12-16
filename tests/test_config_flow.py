"""Test the Lidl Weekly Offers config flow."""

from unittest.mock import patch

import pytest
from homeassistant import config_entries
from homeassistant.core import HomeAssistant
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.lidl.api import Store
from custom_components.lidl.config_flow import LidlConfigFlow
from custom_components.lidl.const import (
    CONF_COUNTRY,
    CONF_STORE_KEY,
    CONF_UPDATE_INTERVAL,
    DOMAIN,
)

pytestmark = pytest.mark.usefixtures("enable_custom_integrations")


async def test_flow_user_setup(hass: HomeAssistant) -> None:
    """Test user setup step of the config flow."""
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    assert result["type"] == "form"
    assert result["step_id"] == "user"

    # Mock search results
    mock_store = Store(
        storeKey="123",
        name="Store 123",
        address="Test Address",
        postalCode="12345",
        locality="Test City",
    )

    with patch(
        "custom_components.lidl.api.LidlAPIClient.search_stores",
        return_value=[mock_store],
    ):
        result = await hass.config_entries.flow.async_configure(
            result["flow_id"],
            {CONF_COUNTRY: "DE", "search_query": "Munich"},
        )
        assert result["type"] == "form"
        assert result["step_id"] == "select_store"

        # Now select the store
        result = await hass.config_entries.flow.async_configure(
            result["flow_id"],
            {CONF_STORE_KEY: "123"},
        )
        if result.get("step_id") == "privacy":
            result = await hass.config_entries.flow.async_configure(
                result["flow_id"], {"privacy_accepted": True}
            )
        assert result["type"] == "create_entry"
        assert result["title"] == "Lidl Store 123"
        assert result["data"] == {
            CONF_COUNTRY: "DE",
            CONF_STORE_KEY: "123",
            "address": "Test Address",
            "city": "Test City",
            "name": "Store 123",
            "postal_code": "12345",
        }


async def test_flow_user_setup_belgium(hass: HomeAssistant) -> None:
    """Test user setup step for Belgium (BE)."""
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    mock_store = Store(
        storeKey="BE0101",
        name="Lidl Brussels",
        address="Rue de la Loi 1",
        postalCode="1000",
        locality="Brussels",
    )
    with patch(
        "custom_components.lidl.api.LidlAPIClient.search_stores",
        return_value=[mock_store],
    ):
        result = await hass.config_entries.flow.async_configure(
            result["flow_id"],
            {CONF_COUNTRY: "BE", "search_query": "Brussels"},
        )
        assert result["type"] == "form"
        assert result["step_id"] == "select_store"

        result = await hass.config_entries.flow.async_configure(
            result["flow_id"],
            {CONF_STORE_KEY: "BE0101"},
        )
        if result.get("step_id") == "privacy":
            result = await hass.config_entries.flow.async_configure(
                result["flow_id"], {"privacy_accepted": True}
            )
        assert result["type"] == "create_entry"
        assert result["title"] == "Lidl Lidl Brussels"
        assert result["data"] == {
            CONF_COUNTRY: "BE",
            CONF_STORE_KEY: "BE0101",
            "address": "Rue de la Loi 1",
            "city": "Brussels",
            "name": "Lidl Brussels",
            "postal_code": "1000",
        }


async def test_flow_already_configured(hass: HomeAssistant) -> None:
    """Test config flow aborts when the same store is already configured."""
    entry = MockConfigEntry(
        domain=DOMAIN,
        title="Lidl Store 123",
        data={CONF_COUNTRY: "DE", CONF_STORE_KEY: "123"},
        unique_id="lidl_123",
    )
    entry.add_to_hass(hass)

    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    mock_store = Store(
        storeKey="123",
        name="Store 123",
        address="Test Address",
        postalCode="12345",
        locality="Test City",
    )
    with patch(
        "custom_components.lidl.api.LidlAPIClient.search_stores",
        return_value=[mock_store],
    ):
        result = await hass.config_entries.flow.async_configure(
            result["flow_id"],
            {CONF_COUNTRY: "DE", "search_query": "Munich"},
        )
        result = await hass.config_entries.flow.async_configure(
            result["flow_id"],
            {CONF_STORE_KEY: "123"},
        )
        assert result["type"] == "abort"
        assert result["reason"] == "already_configured"


async def test_options_flow(hass: HomeAssistant) -> None:
    """Test options flow to configure update interval."""
    entry = MockConfigEntry(
        domain=DOMAIN,
        title="Lidl Store 123",
        data={CONF_COUNTRY: "DE", CONF_STORE_KEY: "123"},
        unique_id="lidl_123",
    )
    entry.add_to_hass(hass)

    result = await hass.config_entries.options.async_init(entry.entry_id)
    assert result["type"] == "form"
    assert result["step_id"] == "init"

    result = await hass.config_entries.options.async_configure(
        result["flow_id"],
        {CONF_UPDATE_INTERVAL: 6},
    )
    assert result["data"] == {
        CONF_UPDATE_INTERVAL: 6,
        "product_filters": [],
        "auto_activate_coupons": False,
        "skip_special_coupons": True,
        "filter_local_store": False,
        "card_number": "",
    }


async def test_options_flow_with_product_filters(hass: HomeAssistant) -> None:
    """Test options flow with product filters configured."""
    entry = MockConfigEntry(
        domain=DOMAIN,
        title="Lidl Store 123",
        data={CONF_COUNTRY: "DE", CONF_STORE_KEY: "123"},
        unique_id="lidl_123",
    )
    entry.add_to_hass(hass)

    result = await hass.config_entries.options.async_init(entry.entry_id)
    assert result["type"] == "form"
    assert result["step_id"] == "init"

    result = await hass.config_entries.options.async_configure(
        result["flow_id"],
        {
            CONF_UPDATE_INTERVAL: 12,
            "product_filters": ["milbona", "kaffee"],
        },
    )
    assert result["data"] == {
        CONF_UPDATE_INTERVAL: 12,
        "product_filters": ["milbona", "kaffee"],
        "auto_activate_coupons": False,
        "skip_special_coupons": True,
        "filter_local_store": False,
        "card_number": "",
    }


async def test_flow_user_remembers_selected_country_on_no_stores_found(
    hass: HomeAssistant,
) -> None:
    """Test that selected country is preserved when store search yields no results."""
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    assert result["type"] == "form"
    assert result["step_id"] == "user"

    # Search in Spain (ES) with no matching stores found
    with patch(
        "custom_components.lidl.api.LidlAPIClient.search_stores",
        return_value=[],
    ):
        result = await hass.config_entries.flow.async_configure(
            result["flow_id"],
            {CONF_COUNTRY: "ES", "search_query": "Nonexistent City"},
        )
        assert result["type"] == "form"
        assert result["step_id"] == "user"
        assert result["errors"] == {"base": "no_stores_found"}

        # Verify default for CONF_COUNTRY in the returned schema matches previous selection 'ES'
        country_field = [
            marker
            for marker in result["data_schema"].schema
            if marker == CONF_COUNTRY or getattr(marker, "schema", None) == CONF_COUNTRY
        ][0]
        assert country_field.default() == "ES"


async def test_manual_token_step_validation(hass: HomeAssistant) -> None:
    """Test manual token step validation when callback URL or token is invalid."""
    flow = LidlConfigFlow()
    flow.hass = hass

    # Missing code in callback URL
    res = await flow.async_step_manual_token(
        {"refresh_token": "com.lidlplus.app://callback?error=access_denied"}
    )
    assert res["type"] == "form"
    assert res["step_id"] == "manual_token"
    assert res["errors"] == {"base": "invalid_token"}

    # Short string
    res = await flow.async_step_manual_token({"refresh_token": "short"})
    assert res["type"] == "form"
    assert res["step_id"] == "manual_token"
    assert res["errors"] == {"base": "invalid_token"}
