"""
Pydantic models mirroring the Form.io component spec.
Single source of truth for validation and serialisation.
"""
from __future__ import annotations

from typing import Annotated, Any, Literal, Union

from pydantic import BaseModel, Field, field_validator, model_validator


# ── Shared primitives ──────────────────────────────────────────────────────

class SelectValue(BaseModel):
    label: str
    value: str


class Validation(BaseModel):
    required: bool = False
    minLength: int | None = None
    maxLength: int | None = None
    min: int | float | None = None
    max: int | float | None = None
    pattern: str | None = None
    custom: str | None = None
    model_config = {"extra": "allow", "populate_by_name": True}


class ConditionalLogic(BaseModel):
    show: bool | None = None
    when: str | None = None
    eq: str | None = None
    json: str | None = None
    model_config = {"extra": "allow"}


# ── Base for all input-capable components ──────────────────────────────────

class BaseComponent(BaseModel):
    key: str = Field(..., min_length=1, max_length=128)
    label: str = Field(..., min_length=1, max_length=256)
    input: bool = True
    hidden: bool = False
    disabled: bool = False
    hideLabel: bool = False
    description: str = ""
    tooltip: str = ""
    customClass: str = ""
    tabindex: str = ""
    conditional: ConditionalLogic | None = None
    customConditional: str = ""
    validate: Validation | None = Field(default=None, alias="validate")
    properties: dict[str, Any] = Field(default_factory=dict)
    model_config = {"extra": "allow", "populate_by_name": True}

    @field_validator("key")
    @classmethod
    def key_is_valid(cls, v: str) -> str:
        import re
        if not re.match(r"^[a-zA-Z][a-zA-Z0-9_]*$", v):
            raise ValueError(f"Key '{v}' must be camelCase starting with a letter.")
        return v


# ── Concrete input types ───────────────────────────────────────────────────

class TextFieldComponent(BaseComponent):
    type: Literal["textfield"] = "textfield"
    placeholder: str = ""
    defaultValue: str = ""
    inputType: str = "text"
    mask: bool = False


class EmailComponent(BaseComponent):
    type: Literal["email"] = "email"
    placeholder: str = ""
    defaultValue: str = ""


class PasswordComponent(BaseComponent):
    type: Literal["password"] = "password"
    placeholder: str = ""


class PhoneNumberComponent(BaseComponent):
    type: Literal["phoneNumber"] = "phoneNumber"
    placeholder: str = ""
    defaultValue: str = ""


class NumberComponent(BaseComponent):
    type: Literal["number"] = "number"
    placeholder: str = ""
    defaultValue: float | int | None = None


class TextAreaComponent(BaseComponent):
    type: Literal["textarea"] = "textarea"
    placeholder: str = ""
    defaultValue: str = ""
    rows: int = 3
    wysiwyg: bool = False
    editor: str = ""


class CheckboxComponent(BaseComponent):
    type: Literal["checkbox"] = "checkbox"
    defaultValue: bool = False


class SelectComponent(BaseComponent):
    type: Literal["select"] = "select"
    placeholder: str = ""
    defaultValue: str = ""
    data: dict[str, Any] = Field(default_factory=lambda: {"values": []})
    dataSrc: str = "values"
    multiple: bool = False
    searchEnabled: bool = True

    @model_validator(mode="after")
    def ensure_data_values(self) -> "SelectComponent":
        if "values" not in self.data:
            self.data["values"] = []
        return self


class RadioComponent(BaseComponent):
    type: Literal["radio"] = "radio"
    defaultValue: str = ""
    values: list[SelectValue] = Field(default_factory=list)
    inline: bool = False


class DateTimeComponent(BaseComponent):
    type: Literal["datetime"] = "datetime"
    placeholder: str = ""
    defaultValue: str = ""
    format: str = "yyyy-MM-dd hh:mm a"
    enableDate: bool = True
    enableTime: bool = True


class DayComponent(BaseComponent):
    type: Literal["day"] = "day"
    defaultValue: str = ""


class TimeComponent(BaseComponent):
    type: Literal["time"] = "time"
    placeholder: str = ""
    format: str = "HH:mm"


class FileComponent(BaseComponent):
    type: Literal["file"] = "file"
    storage: str = "url"
    url: str = ""
    multiple: bool = False
    fileMaxSize: str = "1GB"


class SignatureComponent(BaseComponent):
    type: Literal["signature"] = "signature"
    footer: str = "Sign above"


# ── Layout / structural types ──────────────────────────────────────────────

class HtmlElementComponent(BaseModel):
    """Raw HTML display block — not a form input."""
    type: Literal["htmlelement"] = "htmlelement"
    key: str
    label: str = "HTML"
    tag: str = "div"
    content: str = ""
    input: bool = False
    hidden: bool = False
    customClass: str = ""
    conditional: ConditionalLogic | None = None
    customConditional: str = ""
    model_config = {"extra": "allow"}


class ContentComponent(BaseModel):
    """Alias of htmlelement using 'content' type."""
    type: Literal["content"] = "content"
    key: str
    label: str = ""
    html: str = ""
    input: bool = False
    model_config = {"extra": "allow"}


class ColumnsComponent(BaseModel):
    type: Literal["columns"] = "columns"
    key: str
    label: str = ""
    input: bool = False
    columns: list[dict[str, Any]] = Field(default_factory=list)
    model_config = {"extra": "allow"}


class FieldsetComponent(BaseModel):
    type: Literal["fieldset"] = "fieldset"
    key: str
    label: str = ""
    input: bool = False
    components: list[Any] = Field(default_factory=list)
    model_config = {"extra": "allow"}


class ContainerComponent(BaseModel):
    """Groups fields under a nested data key — the enterprise-form standard."""
    type: Literal["container"] = "container"
    key: str
    label: str = ""
    input: bool = True
    tree: bool = True
    hideLabel: bool = True
    customClass: str = ""
    components: list[Any] = Field(default_factory=list)
    conditional: ConditionalLogic | None = None
    customConditional: str = ""
    model_config = {"extra": "allow"}


class PanelComponent(BaseModel):
    type: Literal["panel"] = "panel"
    key: str
    label: str = ""
    title: str = ""
    input: bool = False
    theme: str = "default"
    collapsible: bool = False
    components: list[Any] = Field(default_factory=list)
    # Wizard-specific
    breadcrumb: str = "default"
    breadcrumbClickable: bool = True
    buttonSettings: dict[str, Any] = Field(
        default_factory=lambda: {"previous": True, "cancel": True, "next": True}
    )
    model_config = {"extra": "allow"}


class ButtonComponent(BaseModel):
    type: Literal["button"] = "button"
    key: str = "submit"
    label: str = "Submit"
    input: bool = True
    action: Literal["submit", "reset", "event", "oauth", "url"] = "submit"
    theme: Literal["primary", "secondary", "success", "danger", "warning", "info", "default"] = "primary"
    size: str = "md"
    disableOnInvalid: bool = True
    model_config = {"extra": "allow"}


# ── Discriminated union ────────────────────────────────────────────────────

AnyComponent = Annotated[
    Union[
        TextFieldComponent,
        EmailComponent,
        PasswordComponent,
        PhoneNumberComponent,
        NumberComponent,
        TextAreaComponent,
        CheckboxComponent,
        SelectComponent,
        RadioComponent,
        DateTimeComponent,
        DayComponent,
        TimeComponent,
        FileComponent,
        SignatureComponent,
        HtmlElementComponent,
        ContentComponent,
        ColumnsComponent,
        FieldsetComponent,
        ContainerComponent,
        PanelComponent,
        ButtonComponent,
    ],
    Field(discriminator="type"),
]


# ── Top-level Form.io schema ───────────────────────────────────────────────

class FormIOSchema(BaseModel):
    display: Literal["form", "wizard", "pdf"] = "form"
    components: list[AnyComponent] = Field(..., min_length=1)
    title: str = ""
    name: str = ""
    type: str = "form"
    tags: list[str] = Field(default_factory=list)
    properties: dict[str, Any] = Field(default_factory=dict)
    model_config = {"extra": "allow"}

    @model_validator(mode="after")
    def wizard_needs_panels(self) -> "FormIOSchema":
        """Wizard mode: every top-level component must be a panel."""
        if self.display == "wizard":
            for comp in self.components:
                if not isinstance(comp, PanelComponent):
                    raise ValueError(
                        f"Wizard display requires all top-level components to be panels, got '{getattr(comp, 'type', '?')}'"
                    )
        return self

    @model_validator(mode="after")
    def must_have_submit(self) -> "FormIOSchema":
        """Ensure at least one submit button exists somewhere in the schema."""
        def _has_submit(components: list) -> bool:
            for c in components:
                if isinstance(c, ButtonComponent) and c.action == "submit":
                    return True
                nested = getattr(c, "components", None) or []
                if nested and _has_submit(nested):
                    return True
                # columns
                for col in getattr(c, "columns", []):
                    if _has_submit(col.get("components", [])):
                        return True
            return False

        if not _has_submit(self.components):
            # Append to last panel (wizard) or top level (form)
            submit = ButtonComponent(type="button", key="submit", label="Submit", action="submit", theme="primary")
            if self.display == "wizard" and self.components:
                last = self.components[-1]
                if isinstance(last, PanelComponent):
                    last.components.append(submit)
                    return self
            self.components.append(submit)
        return self

    def to_formio_dict(self) -> dict[str, Any]:
        return self.model_dump(mode="json", exclude_none=True)