from pydantic import ValidationError
from typing import Union
from datetime import datetime, timedelta, timezone
from unic.utils import time_helpers
from unic.time_unit.validators.models import UnixtimeModelValidator
from unic.time_unit.exceptions.exceptions import UnixtimeValidationError
from unic.core.base_model import BaseModel


class UnixtimeModel(BaseModel):
    def __init__(self):
        super().__init__("timezone")

    def _convert_unixtime(
        self, target_data: str, target_timezone: timezone, unit: str
    ) -> int:
        dt_with_timezone = datetime.fromisoformat(target_data).replace(
            tzinfo=target_timezone
        )
        elapsed = dt_with_timezone - datetime(1970, 1, 1, tzinfo=timezone.utc)
        resolution = (
            timedelta(milliseconds=1) if unit == "msec" else timedelta(seconds=1)
        )
        return elapsed // resolution

    def convert(
        self,
        data: Union[str, list[str]],
        tz: Union[str, None] = None,
        unit: str = "sec",
    ) -> Union[int, list[int]]:
        try:
            input_data = UnixtimeModelValidator(data=data, tz=tz, unit=unit)

            target_timezone = time_helpers.get_timezone(
                model_config=self.model_config, tz=tz
            )

            if isinstance(data, list):
                return [
                    self._convert_unixtime(
                        target_data=data,
                        target_timezone=target_timezone,
                        unit=unit,
                    )
                    for data in input_data.data
                ]
            else:
                return self._convert_unixtime(
                    target_data=input_data.data,
                    target_timezone=target_timezone,
                    unit=unit,
                )

        except ValidationError as e:
            error_messages = "; ".join(err["msg"] for err in e.errors())
            raise UnixtimeValidationError(error_messages)

        except Exception as e:
            error_message = f"An error occurred: {str(e)}"
            raise ValueError(error_message)

    def convert_batch(
        self, data: list[str], tz: Union[str, None] = None, unit: str = "sec"
    ) -> list[int]:
        if not isinstance(data, list):
            raise TypeError("data must be a list of str")

        try:
            input_data = UnixtimeModelValidator(data=data, tz=tz, unit=unit)

            target_timezone = time_helpers.get_timezone(
                model_config=self.model_config, tz=tz
            )

            return [
                self._convert_unixtime(
                    target_data=data,
                    target_timezone=target_timezone,
                    unit=unit,
                )
                for data in input_data.data
            ]

        except ValidationError as e:
            error_messages = "; ".join(err["msg"] for err in e.errors())
            raise UnixtimeValidationError(error_messages)

        except Exception as e:
            error_message = f"An error occurred: {str(e)}"
            raise ValueError(error_message)
