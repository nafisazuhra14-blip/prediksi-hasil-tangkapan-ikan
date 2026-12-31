from pathlib import Path

folder = Path(__file__).resolve().parent / ".streamlit"
folder.mkdir(exist_ok=True)

(folder / "config.toml").write_text(
    '[theme]\n'
    'base = "dark"\n'
    'primaryColor = "#16a39a"\n'
    'backgroundColor = "#081a30"\n'
    'secondaryBackgroundColor = "#122b47"\n'
    'textColor = "#e8f1f8"\n',
    encoding="utf-8",
)
print("Berhasil dibuat:", folder / "config.toml")
