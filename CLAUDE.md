# CLAUDE.md: robot domowy (3-wheels-house-robot)

Projekt prowadzimy **po polsku** (rozmowa, dokumentacja, komentarze, commity). Wyjątek: `README.md` jest po angielsku. Nazwy plików kodu i zmiennych po angielsku, rozdziały książki i listy po polsku.

## Cel

Mały kołowy robot domowy (napęd różnicowy), budowany samodzielnie (bez zestawu), który uczy się jeździć po domu z naśladowania: człowiek prowadzi go padem, mała sieć (MLP / 1D-CNN) uczy się z danych czujników, docelowo robot ma wykonywać proste polecenia ("jedź do kuchni"). Bez schodów, progi do 2 cm. Budżet około 3000 zł bez komputera do treningu. Trening: lokalny PC (Intel i5, 4 rdzenie, 16 GB) albo RunPod.

## Stan na 2026-12-05

- Zamówione: silniki Pololu 4697 ×2, koła 90 mm, piasty, mocowania, kółko kulowe, G2 24v13 ×2, Pi 5 4GB, chłodzenie, microSD, BNO085, VL53L1X ×4, mikrowyłączniki Omron ×4, akumulator Ovonic 6S 2800 mAh, ładowarka ISDT 608AC, torba LiPo, tester napięcia, przetwornica 5 V Pololu D36V50F5, wyłącznik, bezpieczniki, przewody, narzędzia (stacja lutownicza itd.).
- Do kupienia: lidar 2D (LD19/D500, DFR-21991), ESP32-S3-DevKitC-1-N8R8 (SOC-26547), listwy goldpin męskie, płytka uniwersalna 70×90, gniazdo XT60 (KAB-07517), rezystory, kondensatory, śruby M2/M2,5/M3. Pełna lista w `hardware/zakupy.csv`.
- Znane kwestie otwarte: znane ceny dają około 3207 zł (powyżej budżetu 3000 zł); bez lidara robot będzie tylko reaktywny; płeć wtyku XT60 względem akumulatora do sprawdzenia; wyłącznik kołyskowy 24 V jest na granicy przy pełnym pakiecie 25,2 V; po dostawie ISDT sprawdzić kabel sieciowy i gniazdo balansera 7-pin; osie gamepada (Speedlink SL-650010-BK) sprawdzić `jstest`; kółko kulowe 1" może zacinać się na progu 2 cm.
- Jeszcze nie napisane: firmware (ESP32), pakiety ROS 2, skrypty treningowe. Szkice są w książce, rozdziały 4–6.
- Wymiary na rysunkach i w szablonie płyty to szkic układu, nie pomiar. Przed wierceniem przykładać prawdziwe elementy.

## Kluczowe decyzje techniczne

- Konstrukcja: pleksi 4 mm, płyta około 260×200 mm, silniki pod płytą, oś kół około 76 mm od przodu, kółko z tyłu, akumulator tuż za osią, lidar na słupku w środku, 4× ToF nisko z przodu, zderzak z pianki PE z 4 mikrowyłącznikami.
- Napęd: Pololu 4697 (37D, 24 V, 150:1, 68 obr./min, 64 CPR, około 9600 impulsów na obrót wyjścia), koła 90 mm; pierwsze jazdy 0,2 m/s.
- Zasilanie: 6S LiPo, bezpiecznik 10 A, wyłącznik główny, przetwornica D36V50F5 do Pi 5 przez GPIO 5 V (PSU_MAX_CURRENT=5000). **Nigdy nie zasilać Pi jednocześnie z przetwornicy i z USB-C.**
- Sterowanie: ESP32-S3 (PWM, enkodery, ToF, zderzaki, bateria, stop awaryjny) połączony z Pi przez micro-ROS po USB. Pi 5: Ubuntu 24.04 + ROS 2 Jazzy (plan B: Humble w Dockerze albo własny protokół szeregowy). Warstwa bezpieczeństwa na ESP32 ma zawsze ostatnie słowo.
- Piny ESP32: patrz Dodatek A w książce. Unikać GPIO 0, 3, 45, 46, 19–20, 26–37, 48.
- Trening: etapy A (reaktywny), B (cel + poza na mapie), C (polecenia tekstowe). Mała sieć trenuje się na CPU; eksport ONNX, uruchamianie przez onnxruntime na Pi (`policy_node` + `twist_mux`).

## Struktura repozytorium

- `docs/book/` źródła książki (MD) + `docs/book/rys/` rysunki; `docs/Robot_domowy_ksiazka.pdf` wersja PDF; `docs/build_book.sh` buduje całość.
- `hardware/` listy CSV (zakupy, narzędzia) i szablon płyty A4 1:1.
- `tools/drawings/` generatory rysunków (SVG → PNG, szablon PDF). Po zmianie rysunków uruchom `tools/drawings/build.sh`, potem `docs/build_book.sh`.
- `firmware/`, `ros2_ws/`, `training/` jeszcze puste.
- Aktualna lista zakupów jest prowadzona także w arkuszu Claude (Robot domowy – lista zakupów). CSV w repo to migawka; po zakupach aktualizować oba miejsca.

## Zasady pracy

- Najpierw sprawdzać dane w pliku, potem odpowiadać. Nie zmyślać indeksów sklepów, cen ani parametrów części: brak danych zaznaczać jako "do sprawdzenia".
- Zmiany w książce robić w plikach `docs/book/0*.md`, a nie w sklejonym `Robot_domowy_ksiazka.md` (jest generowany).
- Bezpieczeństwo ma pierwszeństwo: LiPo ładować w torbie na niepalnej podkładce, pierwsze uruchomienie napędu na podstawce z kołami w powietrzu, nigdy nie omijać bezpiecznika ani warstwy bezpieczeństwa w firmware.
- Do GitHuba nie wrzucać danych treningowych ani modeli (są w `.gitignore`), ani żadnych sekretów.
