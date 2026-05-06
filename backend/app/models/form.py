"""
Pydantic models that mirror the Form.io component spec.

These models are the single source of truth for what constitutes a valid
Form.io schema.  They are used both for validation of AI output *and* for
serialisation to JSON that Form.io can consume without errors.
"""
from __future__ import annotations

from typing import Annotated, Any, Literal, Union

from pydantic import BaseModel, Field, field_validator, model_validator


# ── Primitive building blocks ─────────────────────────────────────────────────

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

    model_config = {"extra": "allow"}


# ── Base component ────────────────────────────────────────────────────────────

class BaseComponent(BaseModel):
    key: str = Field(..., min_length=1, max_length=128)
    label: str = Field(..., min_length=1, max_length=256)
    input: bool = True
    hidden: bool = False
    disabled: bool = False
    description: str = ""
    tooltip: str = ""
    customClass: str = ""
    tabindex: str = ""
    conditional: ConditionalLogic | None = None
    validate: Validation | None = Field(default=None, alias="validate")
    properties: dict[str, Any] = Field(default_factory=dict)

    model_config = {"extra": "allow", "populate_by_name": True}

    @field_validator("key")
    @classmethod
    def key_is_camel_case(cls, v: str) -> str:
        # Keys must start with a letter and contain only alphanumeric chars / underscores
        import re
        if not re.match(r"^[a-zA-Z][a-zA-Z0-9_]*$", v):
            raise ValueError(f"Component key '{v}' must be camelCase and start with a letter.")
        return v


# ── Concrete component types ──────────────────────────────────────────────────

class TextFieldComponent(BaseComponent):
    type: Literal["textfield"] = "textfield"
    placeholder: str = ""
    prefix: str = ""
    suffix: str = ""
    defaultValue: str = ""
    mask: bool = False
    inputType: str = "text"
    autocomplete: str = ""
    spellcheck: bool = True


class EmailComponent(BaseComponent):
    type: Literal["email"] = "email"
    placeholder: str = ""
    defaultValue: str = ""
    inputType: str = "email"


class PasswordComponent(BaseComponent):
    type: Literal["password"] = "password"
    placeholder: str = ""
    inputType: str = "password"


class PhoneNumberComponent(BaseComponent):
    type: Literal["phoneNumber"] = "phoneNumber"
    placeholder: str = ""
    defaultValue: str = ""
    inputType: str = "tel"
    inputMask: str = "(999) 999-9999"


class NumberComponent(BaseComponent):
    type: Literal["number"] = "number"
    placeholder: str = ""
    defaultValue: float | int | None = None
    delimiter: bool = False
    requireDecimal: bool = False
    decimalLimit: int = 2
    prefix: str = ""
    suffix: str = ""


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
    value: str = ""
    inputType: str = "checkbox"


class SelectComponent(BaseComponent):
    type: Literal["select"] = "select"
    placeholder: str = ""
    defaultValue: str = ""
    data: dict[str, Any] = Field(default_factory=lambda: {"values": []})
    dataSrc: str = "values"
    template: str = "<span>{{ item.label }}</span>"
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
    datepickerMode: str = "day"


class DayComponent(BaseComponent):
    type: Literal["day"] = "day"
    defaultValue: str = ""
    fields: dict[str, Any] = Field(
        default_factory=lambda: {
            "day": {"hide": False, "required": False},
            "month": {"hide": False, "required": False},
            "year": {"hide": False, "required": False},
        }
    )


class TimeComponent(BaseComponent):
    type: Literal["time"] = "time"
    placeholder: str = ""
    defaultValue: str = ""
    format: str = "HH:mm"
    inputType: str = "time"


class FileComponent(BaseComponent):
    type: Literal["file"] = "file"
    storage: str = "base64"
    url: str = ""
    dir: str = ""
    fileNameTemplate: str = ""
    image: bool = False
    fileMinSize: str = "0KB"
    fileMaxSize: str = "1GB"
    fileTypes: list[dict[str, str]] = Field(default_factory=lambda: [{"label": "", "value": ""}])
    multiple: bool = False


class SignatureComponent(BaseComponent):
    type: Literal["signature"] = "signature"
    footer: str = "Sign above"
    width: str = "100%"
    height: str = "150px"
    backgroundColor: str = "rgb(255,255,255)"
    penColor: str = "black"


class ContentComponent(BaseModel):
    """Static HTML content block — not a form input."""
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


class PanelComponent(BaseModel):
    type: Literal["panel"] = "panel"
    key: str
    label: str = "Panel"
    input: bool = False
    title: str = ""
    theme: str = "default"
    components: list[Any] = Field(default_factory=list)

    model_config = {"extra": "allow"}


class ButtonComponent(BaseModel):
    type: Literal["button"] = "button"
    key: str = "submit"
    label: str = "Submit"
    input: bool = True
    action: Literal["submit", "reset", "event", "oauth", "url"] = "submit"
    theme: Literal["primary", "secondary", "success", "danger", "warning", "info", "default"] = "primary"
    size: Literal["sm", "md", "lg"] = "md"
    block: bool = False
    leftIcon: str = ""
    rightIcon: str = ""
    disableOnInvalid: bool = True

    model_config = {"extra": "allow"}


# ── Discriminated union of all component types ────────────────────────────────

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
        ContentComponent,
        ColumnsComponent,
        PanelComponent,
        ButtonComponent,
    ],
    Field(discriminator="type"),
]


# ── Top-level Form.io schema ──────────────────────────────────────────────────

class FormIOSchema(BaseModel):
    display: Literal["form", "wizard", "pdf"] = "form"
    components: list[AnyComponent] = Field(..., min_length=1)
    title: str = ""
    name: str = ""
    path: str = ""
    type: str = "form"
    tags: list[str] = Field(default_factory=list)
    properties: dict[str, Any] = Field(default_factory=dict)

    model_config = {"extra": "allow"}

    @model_validator(mode="after")
    def must_have_submit_button(self) -> "FormIOSchema":
        has_submit = any(
            isinstance(c, ButtonComponent) and c.action == "submit"
            for c in self.components
        )
        if not has_submit:
            self.components.append(
                ButtonComponent(
                    type="button",
                    key="submit",
                    label="Submit",
                    action="submit",
                    theme="primary",
                )
            )
        return self

    def to_formio_dict(self) -> dict[str, Any]:
        """Serialise to a Form.io-compatible dict, excluding unset None fields."""
        return self.model_dump(mode="json", exclude_none=True)