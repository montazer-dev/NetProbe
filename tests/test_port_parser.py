import pytest

from ports.port_parser import parse_ports_arg, validate_port


@pytest.mark.parametrize("port", [1, 22, 80, 443, 65535])
def test_validate_port_accepts_valid_ports(port):
    assert validate_port(port)


@pytest.mark.parametrize("port", [0, -1, 65536, 100000])
def test_validate_port_rejects_out_of_range_ports(port):
    assert not validate_port(port)


@pytest.mark.parametrize(
    "spec, expected",
    [
        ("80", [80]),
        ("22,80,443", [22, 80, 443]),
        ("80,22,80", [22, 80]),
        ("1-5", [1, 2, 3, 4, 5]),
        ("79-81,443", [79, 80, 81, 443]),
        (" 80 , 80-82 ", [80, 81, 82]),
        ("65535", [65535]),
    ],
)
def test_parse_ports_arg_valid_specs(spec, expected):
    assert parse_ports_arg(spec) == expected


@pytest.mark.parametrize(
    "spec",
    [
        "",
        ",",
        "  ",
        "-",
        "0",
        "65536",
        "80-79",
        "abc",
        "80-abc",
        "80-",
        "-80",
        "1-2-3",
        "1,,x",
    ],
)
def test_parse_ports_arg_invalid_specs_exit(spec, capsys):
    with pytest.raises(SystemExit) as excinfo:
        parse_ports_arg(spec)
    assert excinfo.value.code == 1
    assert "[ERROR]" in capsys.readouterr().out
