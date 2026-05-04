class UI:
    """Console UI helper for formatting and display."""

    LINE = "=" * 55
    THIN = "-" * 55

    @staticmethod
    def header(title: str):
        print("\n" + UI.LINE)
        print(f"    {title.upper()}")
        print(UI.LINE)

    @staticmethod
    def subheader(title: str):
        print(f"\n{UI.THIN}")
        print(f"  {title}")
        print(UI.THIN)

    @staticmethod
    def success(msg: str):
        print(f"\n    {msg}")

    @staticmethod
    def error(msg: str):
        print(f"\n   {msg}")

    @staticmethod
    def info(msg: str):
        print(f"\n   {msg}")

    @staticmethod
    def input(prompt: str):
        return input(f"\n    {prompt}: ").strip()

    @staticmethod
    def confirm(prompt: str):
        ans = input(f"\n     {prompt} (yes/no): ").strip().lower()
        return ans in ("yes", "y")

    @staticmethod
    def menu(title: str, options: list[str]):
        UI.subheader(title)
        for i, opt in enumerate(options, 1):
            print(f"    [{i}] {opt}")
        print(f"    [0] Back / Exit")
        return UI.input("Choose an option")

    @staticmethod
    def print_table(headers: list, rows: list, col_widths: list = None):
        if not rows:
            print("\n  (No records found)")
            return
        if not col_widths:
            col_widths = [max(len(str(r[i])) for r in rows + [headers]) + 2 for i in range(len(headers))]

        fmt = "  " + "".join(f"{{:<{w}}}" for w in col_widths)
        print("\n" + UI.THIN)
        print(fmt.format(*headers))
        print(UI.THIN)
        for row in rows:
            print(fmt.format(*[str(v) for v in row]))
        print(UI.THIN)

    @staticmethod
    def get_amount(prompt: str):
        try:
            val = float(UI.input(prompt))
            if val <= 0:
                UI.error("Amount must be positive.")
                return None
            return val
        except ValueError:
            UI.error("Invalid amount. Please enter a number.")
            return None