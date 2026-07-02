# Lab5 i 6 - Projekt koncowy (Python)

Program konwertuje dane pomiedzy formatami:
- `.json`
- `.yml` / `.yaml`
- `.xml`

## Wymagania

- Python 3.10+
- Windows (dla budowania `.exe` przez PyInstaller)

## Instalacja zaleznosci

```powershell
.\installResources.ps1
```

Lub recznie:

```powershell
python -m pip install -r requirements.txt
```

## Uruchomienie CLI

```powershell
python .\project.py pathFile1.x pathFile2.y
```

Przyklad:

```powershell
python .\project.py .\examples\input.json .\examples\output.xml
```

## Uruchomienie wersji UI

```powershell
python .\project.py --ui
```

## Budowanie EXE lokalnie

Wersja CLI (jednoplikowa):

```powershell
pyinstaller --onefile project.py
```

Wersja UI bez konsoli:

```powershell
pyinstaller --onefile --noconsole project.py
```

## GitHub Actions

Workflow jest w pliku `.github/workflows/build-exe.yml` i:
- uruchamia sie raz w tygodniu (`schedule`),
- uruchamia sie po `push` na `master`,
- ma uruchamianie reczne (`workflow_dispatch`),
- buduje `.exe` na `windows-latest`,
- publikuje wynik przez `actions/upload-artifact@v3`.

## Pokrycie Task0-Task9

- Task0: `installResources.ps1`
- Task1: parsowanie argumentow w `project.py`
- Task2-Task3: odczyt/zapis JSON w `converter_app/conversion.py`
- Task4-Task5: odczyt/zapis YAML w `converter_app/conversion.py`
- Task6-Task7: odczyt/zapis XML w `converter_app/conversion.py`
- Task8: UI w `converter_app/ui.py`
- Task9: asynchroniczny odczyt/zapis w UI (`threading.Thread`)

## Sugestia pracy z branchami

Tworz branche zgodnie z wymaganiem:
- `Task0`, `Task1`, ..., `Task9`

Przyklad:

```powershell
git checkout -b Task0
```

## Uwagi o walidacji i bledach

Program sprawdza:
- istnienie pliku wejsciowego,
- poprawne rozszerzenia,
- bledy skladni JSON/YAML/XML,
- bledy odczytu i zapisu plikow.
