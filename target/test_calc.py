from calc import safe_div


if __name__ == "__main__":
    got = safe_div(7, 2)
    assert got == 3.5, f"expected 3.5, got {got}"
    print("PASS: safe_div(7, 2) == 3.5")
