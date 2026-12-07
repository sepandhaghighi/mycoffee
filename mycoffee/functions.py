# -*- coding: utf-8 -*-
"""mycoffee functions."""
from typing import Union, Dict, List
import json
import yaml
import math
import fractions
import argparse
from datetime import datetime, timezone
from mycoffee.params import MESSAGE_TEMPLATE, METHODS_LIST_TEMPLATE, EMPTY_MESSAGE
from mycoffee.params import MY_COFFEE_VERSION, DEFAULT_PARAMS
from mycoffee.params import METHODS_MAP, COFFEE_UNITS_MAP, WATER_UNITS_MAP, TEMPERATURE_UNITS_MAP
from mycoffee.params import RATIO_WARNING_MESSAGE, GRIND_WARNING_MESSAGE, TEMPERATURE_WARNING_MESSAGE
from mycoffee.params import POSITIVE_INTEGER_ERROR_MESSAGE, POSITIVE_FLOAT_ERROR_MESSAGE
from mycoffee.params import MY_COFFEE_OVERVIEW, MY_COFFEE_REPO
from mycoffee.params import SAVE_FILE_ERROR_MESSAGE, SAVE_FILE_SUCCESS_MESSAGE
from mycoffee.params import MODE_TO_NAME
from mycoffee.params import DATE_ISO_8601_FORMAT, DATE_DISPLAY_FORMAT
from art import tprint, text2art
from typio import type_print, TypeMode


def print_mycoffee_info() -> None:
    """Print mycoffee details."""
    type_print(text2art("MyCoffee"), mode=TypeMode.LINE, delay=0.1)
    type_print(text2art("V:" + MY_COFFEE_VERSION), mode=TypeMode.LINE, delay=0.1)
    type_print(MY_COFFEE_OVERVIEW, mode=TypeMode.CHAR, delay=0.05)
    type_print("Repo : " + MY_COFFEE_REPO, mode=TypeMode.CHAR, delay=0.05)


def get_date_now() -> str:
    """Return the current UTC datetime as an ISO 8601 string."""
    utc_now = datetime.utcnow().replace(tzinfo=timezone.utc)
    return utc_now.strftime(DATE_ISO_8601_FORMAT)


def format_date(input_date: str) -> str:
    """
    Convert an ISO 8601 datetime string (UTC) into local time and format it for display.

    :param input_date: a datetime string in ISO 8601 format (UTC)
    """
    utc_date = datetime.strptime(input_date, DATE_ISO_8601_FORMAT).replace(tzinfo=timezone.utc)
    local_date = utc_date.astimezone()
    return local_date.strftime(DATE_DISPLAY_FORMAT)


def validate_positive_int(string: str) -> int:
    """
    Validate and return a positive integer or raise argparse.ArgumentTypeError.

    :param string: input string
    """
    try:
        number = int(string)
        if number <= 0:
            raise Exception
        return number
    except Exception:
        raise argparse.ArgumentTypeError(POSITIVE_INTEGER_ERROR_MESSAGE.format(string=string))


def validate_positive_float(string: str) -> float:
    """
    Validate and return a positive float or raise argparse.ArgumentTypeError.

    :param string: input string
    """
    try:
        number = float(string)
        if number <= 0:
            raise Exception
        return number
    except Exception:
        raise argparse.ArgumentTypeError(POSITIVE_FLOAT_ERROR_MESSAGE.format(string=string))


def is_int(number: Union[int, float]) -> bool:
    """
    Check that input number is int or not.

    :param number: input number
    """
    if int(number) == number:
        return True
    return False


def format_result(params: Dict[str, Union[str, int, float, dict]]) -> str:
    """
    Format result.

    :param params: parameters
    """
    result = MESSAGE_TEMPLATE.format(
        date=format_date(params["date"]),
        method=params["method"],
        cups=params["cups"],
        coffee=params["coffee"],
        water=params["water"],
        ratio=params["ratio"],
        message=params["message"],
        grind=params["grind"],
        temperature=params["temperature"],
        strength=params["strength"],
        mode=MODE_TO_NAME[params["mode"]])
    return result


def print_result(params: Dict[str, Union[str, int, float, dict]], ignore_warnings: bool = False) -> None:
    """
    Print result.

    :param params: parameters
    :param ignore_warnings: ignore warnings flag
    """
    tprint("MyCoffee", font="bulbhead")
    print(format_result(params))
    if not ignore_warnings:
        warnings_list = params["warnings"]
        if len(warnings_list) > 0:
            for message in warnings_list:
                print("[Warning] " + message)


def save_result(
        params: Dict[str, Union[str, int, float, dict]],
        file_path: str,
        file_format: str = "text",
        ignore_warnings: bool = False) -> Dict[str, Union[bool, str]]:
    """
    Save result.

    :param params: parameters
    :param file_path: file path
    :param file_format: file format
    :param ignore_warnings: ignore warnings flag
    """
    details = {"status": True, "message": SAVE_FILE_SUCCESS_MESSAGE}
    try:
        if file_format == "json":
            save_result_json(params, file_path, ignore_warnings)
        elif file_format == "yaml":
            save_result_yaml(params, file_path, ignore_warnings)
        else:
            save_result_text(params, file_path, ignore_warnings)
    except Exception as e:
        details["status"] = False
        details["message"] = str(e)
    return details


def save_result_text(params: Dict[str, Union[str, int, float, dict]],
                     file_path: str, ignore_warnings: bool = False) -> None:
    """
    Save result as a text file.

    :param params: parameters
    :param file_path: file path
    :param ignore_warnings: ignore warnings flag
    """
    result = format_result(params).strip()
    if not ignore_warnings:
        warnings_list = params["warnings"]
        if len(warnings_list) > 0:
            result += "\n\n"
            for message in warnings_list:
                result += "[Warning] " + message + "\n"
    with open(file_path, "w") as file:
        file.write(result)


def prepare_result_for_saving(
        params: Dict[str, Union[str, int, float, dict]],
        ignore_warnings: bool = False) -> Dict[str, Union[str, int, float, dict]]:
    """
    Prepare result parameters for saving.
    
    :param params: parameters
    :param ignore_warnings: ignore warnings flag
    """
    result = params.copy()
    result["mycoffee_version"] = MY_COFFEE_VERSION
    if ignore_warnings:
        result["warnings"] = []
    return result


def save_result_json(params: Dict[str, Union[str, int, float, dict]],
                     file_path: str, ignore_warnings: bool = False) -> None:
    """
    Save result as a JSON file.

    :param params: parameters
    :param file_path: file path
    :param ignore_warnings: ignore warnings flag
    """
    result = params.copy()
    result["mycoffee_version"] = MY_COFFEE_VERSION
    if ignore_warnings:
        result["warnings"] = []
    with open(file_path, "w") as file:
        json.dump(result, file)


def save_result_yaml(params: Dict[str, Union[str, int, float, dict]],
                     file_path: str, ignore_warnings: bool = False) -> None:
    """
    Save result as a YAML file.

    :param params: parameters
    :param file_path: file path
    :param ignore_warnings: ignore warnings flag
    """
    result = params.copy()
    result["mycoffee_version"] = MY_COFFEE_VERSION
    if ignore_warnings:
        result["warnings"] = []
    with open(file_path, "w") as file:
        yaml.safe_dump(result, file, default_flow_style=False)


def get_warnings(params: Dict[str, Union[str, int, float]]) -> List[str]:
    """
    Get warnings as a list.

    :param params: parameters
    """
    warnings_list = []
    method = params["method"]
    if not check_ratio_limits(method=method, ratio=params["ratio"]):
        ratio_lower_limit = METHODS_MAP[method]["ratio_lower_limit"]
        ratio_upper_limit = METHODS_MAP[method]["ratio_upper_limit"]
        warnings_list.append(
            RATIO_WARNING_MESSAGE.format(
                method=method,
                lower_limit=str(ratio_lower_limit),
                upper_limit=str(ratio_upper_limit)))
    if not check_grind_limits(method=method, grind=params["grind"]["value"]):
        grind_lower_limit = METHODS_MAP[method]["grind_lower_limit"]
        grind_upper_limit = METHODS_MAP[method]["grind_upper_limit"]
        warnings_list.append(
            GRIND_WARNING_MESSAGE.format(
                method=method,
                lower_limit=str(grind_lower_limit),
                upper_limit=str(grind_upper_limit)))
    if not check_temperature_limits(
            method=method,
            temperature=params["temperature"]["value"],
            temperature_unit=params["temperature"]["unit"]):
        temperature_lower_limit = convert_temperature(
            METHODS_MAP[method]["temperature_lower_limit"],
            from_unit="C",
            to_unit=params["temperature"]["unit"],
            digits=params["digits"])
        temperature_upper_limit = convert_temperature(
            METHODS_MAP[method]["temperature_upper_limit"],
            from_unit="C",
            to_unit=params["temperature"]["unit"],
            digits=params["digits"])
        warnings_list.append(
            TEMPERATURE_WARNING_MESSAGE.format(
                method=method,
                lower_limit=str(temperature_lower_limit),
                upper_limit=str(temperature_upper_limit),
                unit=params["temperature"]["unit"]))
    return warnings_list


def get_grind_type(grind: int) -> str:
    """
    Return grind type.

    :param grind: grind size
    """
    if grind <= 200:
        return "Extra-Fine"
    elif grind <= 400:
        return "Fine"
    elif grind <= 600:
        return "Medium-Fine"
    elif grind <= 800:
        return "Medium"
    elif grind <= 1000:
        return "Medium-Coarse"
    elif grind <= 1200:
        return "Coarse"
    return "Extra-Coarse"


def get_brew_strength(ratio: float) -> str:
    """
    Return brew strength.

    :param ratio: coffee to water ratio
    """
    strength_labels = ["Very Weak", "Weak", "Medium", "Strong", "Very Strong"]
    thresholds = [1 / 40, 1 / 22, 1 / 15, 1 / 12, 1 / 8]

    if ratio < thresholds[0]:
        return strength_labels[0]
    elif ratio < thresholds[1]:
        return strength_labels[1]
    elif ratio < thresholds[2]:
        return strength_labels[2]
    elif ratio < thresholds[3]:
        return strength_labels[3]
    else:
        return strength_labels[4]


def load_method_params(method_name: str) -> Dict[str, Union[str, int, float]]:
    """
    Load method params.

    :param method_name: method name
    """
    method_params = dict()
    for item in DEFAULT_PARAMS:
        if item in METHODS_MAP[method_name]:
            method_params[item] = METHODS_MAP[method_name][item]
        else:
            method_params[item] = DEFAULT_PARAMS[item]
    return method_params


def show_list(title: str, items: Dict[str, dict], key: str) -> None:
    """
    Show a sorted list of items.
    
    :param title: title displayed above the list
    :param items: mapping containing the items to display
    :param key: key used to retrieve each item's description
    """
    print(title + " list:\n")
    for i, item in enumerate(sorted(items), 1):
        print(
            METHODS_LIST_TEMPLATE.format(
                index=i,
                item=item,
                data=items[item][key]))


def show_methods_list() -> None:
    """Show methods list."""
    show_list("Methods", METHODS_MAP, "message")


def show_coffee_units_list() -> None:
    """Show coffee units list."""
    show_list("Coffee units", COFFEE_UNITS_MAP, "name")


def show_water_units_list() -> None:
    """Show water units list."""
    show_list("Water units", WATER_UNITS_MAP, "name")


def show_temperature_units_list() -> None:
    """Show temperature units list."""
    show_list("Temperature units", TEMPERATURE_UNITS_MAP, "name")


def load_params(args: argparse.Namespace) -> Dict[str, Union[str, int, float]]:
    """
    Load params as a dictionary.

    :param args: input arguments
    """
    params = load_method_params(args.method)
    for item in params:
        if getattr(args, item) is not None:
            params[item] = getattr(args, item)
    if getattr(args, "water") is None:
        params["water"] = convert_water(params["water"], params["water_unit"])
    if getattr(args, "coffee") is None:
        params["coffee"] = convert_coffee(params["coffee"], params["coffee_unit"])
    if getattr(args, "temperature") is None:
        params["temperature"] = convert_temperature(
            params["temperature"],
            from_unit="C",
            to_unit=params["temperature_unit"],
            digits=params["digits"])
    params["method"] = args.method
    return params


def filter_params(params: Dict[str, Union[str, int, float]]) -> Dict[str, Union[str, int, float]]:
    """
    Filter params.

    :param params: parameters
    """
    digits = params["digits"]
    items = [
        ("coffee", "cup"),
        ("coffee", "total"),
        ("water", "cup"),
        ("water", "total"),
        ("coffee", "ratio"),
        ("water", "ratio"),
        ("temperature", "value"),
        ("ratio",)
    ]
    for item in items:
        if len(item) == 2:
            key1, key2 = item
            value = round(params[key1][key2], digits)
            params[key1][key2] = int(value) if is_int(value) else value
        else:
            key = item[0]
            value = round(params[key], digits)
            params[key] = int(value) if is_int(value) else value
    if len(params["message"]) == 0:
        params["message"] = EMPTY_MESSAGE
    return params


def check_ratio_limits(method: str, ratio: float) -> bool:
    """
    Return True if the ratio is within limits, otherwise False.

    :param method: brewing method
    :param ratio: coffee/water ratio
    """
    if "ratio_lower_limit" in METHODS_MAP[method] and "ratio_upper_limit" in METHODS_MAP[method]:
        ratio_lower_limit = float(METHODS_MAP[method]["ratio_lower_limit"])
        ratio_upper_limit = float(METHODS_MAP[method]["ratio_upper_limit"])
        if ratio < ratio_lower_limit or ratio > ratio_upper_limit:
            return False
    return True


def check_grind_limits(method: str, grind: int) -> bool:
    """
    Return True if the grind is within limits, otherwise False.

    :param method: brewing method
    :param grind: grind size
    """
    if "grind_lower_limit" in METHODS_MAP[method] and "grind_upper_limit" in METHODS_MAP[method]:
        grind_lower_limit = METHODS_MAP[method]["grind_lower_limit"]
        grind_upper_limit = METHODS_MAP[method]["grind_upper_limit"]
        if grind < grind_lower_limit or grind > grind_upper_limit:
            return False
    return True


def convert_temperature(value: float, from_unit: str, to_unit: str, digits: int = 3) -> float:
    """
    Convert temperature.

    :param value: temperature value to convert
    :param from_unit: unit of the input value
    :param to_unit: unit to convert to
    :param digits: number of digits up to which the result is rounded
    """
    from_unit = from_unit.upper()
    to_unit = to_unit.upper()

    result = value
    if from_unit != to_unit:
        if from_unit == 'F':
            celsius = (value - 32) * 5 / 9
        elif from_unit == 'K':
            celsius = value - 273.15
        else:
            celsius = value

        if to_unit == 'F':
            result = (celsius * 9 / 5) + 32
        elif to_unit == 'K':
            result = celsius + 273.15
        else:
            result = celsius
    result = round(result, digits)
    if is_int(result):
        result = int(result)
    return result


def check_temperature_limits(method: str, temperature: float, temperature_unit: str) -> bool:
    """
    Return True if the temperature is within limits, otherwise False.

    :param method: brewing method
    :param temperature: temperature value
    :param temperature_unit: temperature unit
    """
    if "temperature_lower_limit" in METHODS_MAP[method] and "temperature_upper_limit" in METHODS_MAP[method]:
        temperature = convert_temperature(temperature, from_unit=temperature_unit, to_unit="C")
        temperature_lower_limit = METHODS_MAP[method]["temperature_lower_limit"]
        temperature_upper_limit = METHODS_MAP[method]["temperature_upper_limit"]
        if temperature < temperature_lower_limit or temperature > temperature_upper_limit:
            return False
    return True


def convert_coffee(coffee: float, unit: str, reverse: bool = False) -> Union[float, int]:
    """
    Convert and return the coffee amount as a float or int.

    :param coffee: coffee amount
    :param unit: coffee unit
    :param reverse: reverse convert flag
    """
    rate = COFFEE_UNITS_MAP[unit]["rate"]
    if reverse:
        rate = 1 / rate
    coffee = coffee * rate
    if unit == "cb":
        coffee = math.ceil(coffee)
    return coffee


def convert_water(water: float, unit: str, reverse: bool = False) -> Union[float, int]:
    """
    Convert and return the water amount as a float or int.

    :param water: water amount
    :param unit: water unit
    :param reverse: reverse convert flag
    """
    rate = WATER_UNITS_MAP[unit]["rate"]
    if reverse:
        rate = 1 / rate
    water = water * rate
    return water


def calculate_coffee(ratio: float, water: float, water_unit: str, coffee_unit: str) -> float:
    """
    Calculate coffee.

    :param ratio: coffee/water ratio
    :param water: water amount
    :param water_unit: water unit
    :param coffee_unit: coffee unit
    """
    water_gram = convert_water(water, water_unit, True)
    coffee_gram = water_gram * ratio
    coffee = convert_coffee(coffee_gram, coffee_unit)
    return coffee


def calculate_water(ratio: float, coffee: float, water_unit: str, coffee_unit: str) -> float:
    """
    Calculate water.

    :param ratio: coffee/water ratio
    :param coffee: coffee amount
    :param water_unit: water unit
    :param coffee_unit: coffee unit
    """
    coffee_gram = convert_coffee(coffee, coffee_unit, True)
    water_gram = coffee_gram * (1 / ratio)
    water = convert_water(water_gram, water_unit)
    return water


def calculate_ratio(coffee: float, water: float, coffee_unit: str, water_unit: str) -> float:
    """
    Calculate ratio.

    :param coffee: coffee amount
    :param water: water amount
    :param coffee_unit: coffee unit
    :param water_unit: water unit
    """
    coffee_gram = convert_coffee(coffee, coffee_unit, True)
    water_gram = convert_water(water, water_unit, True)
    ratio = coffee_gram / water_gram
    return ratio


def get_result_by_water(params: Dict[str, Union[str, int, float]],
                        enable_filter: bool = True) -> Dict[str, Union[str, int, float, dict]]:
    """
    Get result by water.

    :param params: parameters
    :param enable_filter: filter flag
    """
    result_params = params.copy()
    result_params["ratio"] = params["coffee_ratio"] / params["water_ratio"]
    result_params["coffee"] = {
        "total": None,
        "cup": calculate_coffee(
            ratio=result_params["ratio"],
            water=params["water"],
            water_unit=params["water_unit"],
            coffee_unit=params["coffee_unit"]),
        "ratio": params["coffee_ratio"],
        "unit": params["coffee_unit"]}
    result_params["water"] = {
        "total": result_params["cups"] * params["water"],
        "cup": params["water"],
        "ratio": params["water_ratio"],
        "unit": params["water_unit"]}
    result_params["grind"] = {
        "unit": "um",
        "value": params["grind"],
        "type": get_grind_type(params["grind"]),
    }
    result_params["temperature"] = {
        "unit": params["temperature_unit"],
        "value": params["temperature"]
    }
    for item in ["temperature_unit", "water_ratio", "coffee_ratio", "coffee_unit", "water_unit"]:
        del result_params[item]
    result_params["coffee"]["total"] = result_params["cups"] * result_params["coffee"]["cup"]
    result_params["strength"] = get_brew_strength(ratio=result_params["ratio"])
    if enable_filter:
        result_params = filter_params(result_params)
    result_params["warnings"] = get_warnings(result_params)
    result_params["date"] = get_date_now()
    return result_params


def get_result_by_coffee(params: Dict[str, Union[str, int, float]],
                         enable_filter: bool = True) -> Dict[str, Union[str, int, float, dict]]:
    """
    Get result by coffee.

    :param params: parameters
    :param enable_filter: filter flag
    """
    result_params = params.copy()
    result_params["ratio"] = params["coffee_ratio"] / params["water_ratio"]
    result_params["coffee"] = {
        "total": result_params["cups"] * params["coffee"],
        "cup": params["coffee"],
        "ratio": params["coffee_ratio"],
        "unit": params["coffee_unit"]}
    result_params["water"] = {
        "total": None,
        "cup": calculate_water(
            ratio=result_params["ratio"],
            coffee=params["coffee"],
            water_unit=params["water_unit"],
            coffee_unit=params["coffee_unit"]),
        "ratio": params["water_ratio"],
        "unit": params["water_unit"]}
    result_params["grind"] = {
        "unit": "um",
        "value": params["grind"],
        "type": get_grind_type(params["grind"]),
    }
    result_params["temperature"] = {
        "unit": params["temperature_unit"],
        "value": params["temperature"]
    }
    for item in ["temperature_unit", "water_ratio", "coffee_ratio", "coffee_unit", "water_unit"]:
        del result_params[item]
    result_params["water"]["total"] = result_params["cups"] * result_params["water"]["cup"]
    result_params["strength"] = get_brew_strength(ratio=result_params["ratio"])
    if enable_filter:
        result_params = filter_params(result_params)
    result_params["warnings"] = get_warnings(result_params)
    result_params["date"] = get_date_now()
    return result_params


def get_result_by_coffee_and_water(params: Dict[str, Union[str, int, float]],
                                   enable_filter: bool = True) -> Dict[str, Union[str, int, float, dict]]:
    """
    Get result by coffee and water.

    :param params: parameters
    :param enable_filter: filter flag
    """
    result_params = params.copy()
    result_params["ratio"] = calculate_ratio(
        result_params["coffee"],
        result_params["water"],
        result_params["coffee_unit"],
        result_params["water_unit"])
    ratio_fraction = fractions.Fraction(result_params["ratio"]).limit_denominator()
    result_params["coffee"] = {
        "total": result_params["cups"] * params["coffee"],
        "cup": params["coffee"],
        "ratio": ratio_fraction.numerator,
        "unit": params["coffee_unit"]}
    result_params["water"] = {
        "total": result_params["cups"] * params["water"],
        "cup": params["water"],
        "ratio": ratio_fraction.denominator,
        "unit": params["water_unit"]}
    result_params["grind"] = {
        "unit": "um",
        "value": params["grind"],
        "type": get_grind_type(params["grind"]),
    }
    result_params["temperature"] = {
        "unit": params["temperature_unit"],
        "value": params["temperature"]
    }
    for item in ["temperature_unit", "water_ratio", "coffee_ratio", "coffee_unit", "water_unit"]:
        del result_params[item]
    result_params["strength"] = get_brew_strength(ratio=result_params["ratio"])
    if enable_filter:
        result_params = filter_params(result_params)
    result_params["warnings"] = get_warnings(result_params)
    result_params["date"] = get_date_now()
    return result_params


def get_result(params: Dict[str, Union[str, int, float]],
               enable_filter: bool = True) -> Dict[str, Union[str, int, float, dict]]:
    """
    Get result.

    :param params: parameters
    :param enable_filter: filter flag
    """
    if params["mode"] == "water-to-coffee":
        result_params = get_result_by_water(params=params, enable_filter=enable_filter)
    elif params["mode"] == "coffee-to-water":
        result_params = get_result_by_coffee(params=params, enable_filter=enable_filter)
    else:
        result_params = get_result_by_coffee_and_water(params=params, enable_filter=enable_filter)
    return result_params


def run_program(args: argparse.Namespace) -> None:
    """
    Run program.

    :param args: input arguments
    """
    if args.version:
        print(MY_COFFEE_VERSION)
    elif args.info:
        print_mycoffee_info()
    elif args.methods_list:
        show_methods_list()
    elif args.coffee_units_list:
        show_coffee_units_list()
    elif args.water_units_list:
        show_water_units_list()
    elif args.temperature_units_list:
        show_temperature_units_list()
    else:
        input_params = load_params(args)
        result_params = get_result(input_params)
        print_result(params=result_params, ignore_warnings=args.ignore_warnings)
        if args.save_path:
            save_details = save_result(
                params=result_params,
                file_path=args.save_path,
                file_format=args.save_format,
                ignore_warnings=args.ignore_warnings)
            if not save_details["status"]:
                print(SAVE_FILE_ERROR_MESSAGE)
            else:
                print(save_details["message"])
