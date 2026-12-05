\newpage

# 3. Składanie robota

Montaż jest podzielony na dziesięć etapów. Po każdym etapie jest **kontrola**: nie przechodź dalej, jeśli się nie zgadza. Rób zdjęcia po każdym etapie.

## 3.0 Układ robota (widok z góry)

Poniższe rysunki pokazują złożonego robota. Numery części są takie same na wszystkich rysunkach i mają legendę przy rysunku 1.

![Widok z góry z numerami części](rys/fig01_gora.png){ width=88% }

![Widok z boku (przód po lewej)](rys/fig02_bok.png){ width=88% }

![Widok z przodu](rys/fig03_przod.png){ width=80% }

![Widok z góry z wymiarami w mm, liczonymi od przodu płyty](rys/fig04_wymiary.png){ width=85% }

![Wizualizacja przestrzenna (rzut izometryczny). Kolory i kształty części są przybliżone.](rys/fig05_izometria.png){ width=90% }

Rysunki są schematyczne: wymiary i położenia pochodzą z mojego szkicu rozmieszczenia, nie z pomiaru prawdziwych części. Traktuj je jako punkt wyjścia i sprawdź na stole przed wierceniem (patrz 3.1 oraz Dodatek D).

Przybliżone wymiary i położenia (do weryfikacji na stole):

- płyta: około 26 cm (długość) × 20 cm (szerokość),
- oś kół: około 5–6 cm przed środkiem płyty,
- akumulator: tuż za osią (środek ciężkości między osią kół a kółkiem podporowym),
- kółko podporowe: przy tylnej krawędzi,
- całkowita szerokość z kołami: około 21–22 cm (zależy od dokładnego ułożenia silników).

## 3.1 Przygotowanie

**Czas:** około godziny.

1. Wydrukuj **szablon 1:1** płyty 26 × 20 cm (plik `Szablon_plyty_A4_1do1.pdf`, Dodatek D; drukuj w 100%, bez dopasowania do strony, i sprawdź linijką pasek skali 100 mm). Szablon mieści się na jednej kartce A4 w poziomie. Połóż na nim silniki z mocowaniami, kółko podporowe, akumulator, Raspberry Pi, płytkę uniwersalną, lidar. Obrysy na szablonie to propozycja: przesuwaj elementy, aż układ będzie rozsądny, i dopiero wtedy zaznaczaj otwory.
2. Zmierz kółko podporowe i przyszłe położenie płyty względem podłogi (patrz 3.3). To ustala wysokość tulejek pod kółkiem.
3. Przygotuj drobne mocowania. **Raspberry Pi 5, lidar i inne moduły mają otwory M2,5 lub M2, nie M3.** Sprawdź w kartach produktów, jakie śruby i tulejki potrzebuje każdy moduł, i uzupełnij zestaw przed montażem (dodałem to do listy zakupów).

> **Kontrola:** wszystkie elementy mieszczą się na szablonie, a wyznaczone położenie osi i akumulatora zapewnia równowagę: środek ciężkości między osią a kółkiem.

## 3.2 Płyta nośna

**Czas:** 1–2 godziny. **Okulary ochronne obowiązkowe.**

1. Zaznacz na pleksi linię cięcia: docelowo około 20 × 26 cm z płyty 30 × 20 cm. Cięcie w dłuższym boku: z 30 cm zostaje około 26 cm.
2. Pleksi tnie się nacinając nożykiem do pleksi (skryber) po kilka razy wzdłuż linii (z liniałem), potem łamie na krawędzi stołu, albo piłą włosową. Zdejmij folię ochronną dopiero po cięciu i wierceniu.
3. Zaokrąglij narożniki pilnikiem i zeszlifuj krawędzie papierem ściernym. Ostre narożniki to ryzyko dla kabli i palców.
4. Przenieś szablon na pleksi (przyklej go taśmą malarską do osłonowej folii i przekłuj punkty ostrym punktakiem) i zaznacz otwory: mocowania silników, kółko podporowe, tuleje pod Pi i hub, słupek lidara, zderzak, otwory na przeprowadzenie kabli, pasek rzep akumulatora (dwie szczeliny lub cztery otwory).
5. Wierć w pleksi **wiertłem do plastiku** lub zwykłym z ostrzem o małym kącie, na małych obrotach. Podkładaj kawałek drewna pod spodem. Zacznij od wiertła 2 mm, potem docelowo 3,2 mm pod M3. Przyklej taśmę malarską w miejscu otworu, żeby pleksi nie pękło.
6. Nie dokręcaj śrub M3 na siłę, bo pleksi pęka wokół otworu.

> **Kontrola:** wszystkie otwory są na miejscu, krawędzie gładkie, brak pęknięć.

## 3.3 Silniki, koła i kółko podporowe

**Czas:** około godziny.

1. Zamontuj piasty na wałach silników (D-shaft 6 mm). Dokręć śrubę ustalającą na płaskiej części wału. Warto dać kroplę kleju do gwintów (średniej siły) na śrubę ustalającą.
2. Przykręć koła do piast śrubami z zestawu.
3. Przykręć mocowania do silników, a silniki do płyty od spodu (zgodnie ze szablonem). Silniki mają być współosiowe i symetryczne względem środka szerokości.
4. Zamontuj kółko podporowe z tyłu. Jeśli jest za niskie lub za wysokie względem osi, dodaj tuleje dystansowe, żeby płyta była **pozioma** na podłodze.
5. Postaw robota na podłodze (bez elektroniki) i sprawdź: płyta pozioma, koła w jednej linii, brak otarć o płytę.
6. Przetestuj próg: wjedź kołem i kółkiem na deskę o wysokości 2 cm. Kółko kulowe 1" może zahaczyć i się zaciąć: jeśli tak, wymień na kółko skrętne o większej średnicy (50–60 mm).

> **Kontrola:** robot toczy się swobodnie, płyta pozioma, próg 2 cm do przejechania ręcznie, bez zahaczenia. Jeśli kółko zawadza o próg, rozwiąż to teraz.

**Środek ciężkości:** połóż tymczasowo akumulator i Pi na swoich miejscach. Popchnij robota do przodu i hamuj gwałtownie. Jeśli unosi się tył, przesuń akumulator do przodu (bliżej osi); jeśli przechyla się do przodu, w stronę kółka.

## 3.4 Okablowanie zasilania

**Czas:** około 2 godzin. **Akumulator odłączony przez cały etap.**

Schemat (grubość: przewody 14 AWG silikonowe):

```
 XT60 (gniazdo) --+-- czerwony --> [bezpiecznik 10 A] --> [wyłącznik] --> szyna +
                  |
                  +-- czarny  ---------------------------------------> szyna -
 
 szyna + : sterownik L (VIN), sterownik P (VIN), przetwornica 5 V (VIN)
 szyna - : sterownik L (GND), sterownik P (GND), przetwornica 5 V (GND)
```

1. Przylutuj wtyk XT60 z przewodami (gniazdo z przewodem z zestawu) lub zacisk. Czerwony do plusa, czarny do minusa. Ogrzej lut i zabezpiecz rurką termokurczliwą. Sprawdź polaryzację multimetrem zanim cokolwiek podłączysz.
2. Zamontuj oprawę bezpiecznika na płycie. Zrób wejście od plusa akumulatora przez bezpiecznik, potem do wyłącznika. Wyłącznik zamocuj tak, żeby był łatwo dostępny z zewnątrz (np. na tylnej krawędzi).
3. Za wyłącznikiem zrób **rozdzielnik**: lutem połącz przewód plus z trzema odnogami (sterownik L, sterownik P, przetwornica). To samo dla minusa. Zabezpiecz lutowania rurką termokurczliwą. Zostaw luz przewodu.
4. Rozważ kondensator elektrolityczny (np. 470 µF / 35 V lub więcej) równolegle do zasilania **każdego** sterownika, blisko zacisków VIN/GND: stabilizuje napięcie przy skokach prądu i chroni przed przepięciami przy hamowaniu. Zwróć uwagę na polaryzację kondensatora. (Dodałem do listy zakupów.)
5. Poprowadź przewody przy płycie i zabezpiecz opaskami zaciskowymi, z zapasem na ruch.

> **Kontrola:** multimetr: ciągłość wszędzie, gdzie ma być; brak ciągłości między plusem a minusem (brak zwarcia, wyłącznik wł. i wył.). Napięcie z zasilacza 12 V na szynie plus po włączeniu wyłącznika.

## 3.5 Hub: płytka uniwersalna

**Czas:** 2–3 godziny. Tu zapada najwięcej ryzyka pomyłek, więc pracuj powoli i według Dodatku A.

Hub to płytka 70 × 90 mm, na której:

- siedzi ESP32-S3 w dwóch żeńskich listwach goldpin,
- są złącza (męskie listwy goldpin) na: 2 silniki/sterowniki, 2 enkodery, 4 czujniki ToF, IMU, 4 mikrowyłączniki, zasilanie 3,3 V, 5 V i masę,
- są elementy pasywne: dzielniki napięcia na sygnałach enkoderów, dzielnik pomiaru napięcia akumulatora, ewentualne podciągania I2C.

Kolejność:

1. Rozmieść elementy na płytce na sucho. Antena ESP32 powinna wystawać poza krawędź lub być z dala od przewodów silnikowych.
2. Przylutuj żeńskie listwy pod ESP32. Przed wpięciem modułu **sprawdź, czy rozstaw jest dobry** (wpięty moduł ma wejść bez siły).
3. Przylutuj listwy złącz dla czujników, silników itd.
4. Poprowadź szynę 3,3 V, szynę 5 V i masę wzdłuż płytki grubszym przewodem. Masa jest wspólna w jednym punkcie („gwiazda").
5. Wlutuj dzielniki: dla każdego z 4 sygnałów enkoderów 1,8 kΩ (do sygnału z enkodera) i 3,3 kΩ (do masy), punkt środkowy do GPIO. Dla pomiaru akumulatora: 100 kΩ w górę, 12 kΩ w dół, środek do GPIO oraz kondensator 100 nF do masy na wejściu ADC (patrz Dodatek A).
6. Wykonaj połączenia pod płytką krótkimi odcinkami przewodu. Zaznacz markerem lub etykietą na płytce, który przewód idzie gdzie.
7. Przed włożeniem ESP32: multimetrem sprawdź brak zwarcia między 3,3 V, 5 V i masą oraz poprawność każdego połączenia z Dodatku A.

> **Kontrola:** brak zwarć między szynami; wszystkie połączenia zgodne z tabelą pinów. Dopiero wtedy włóż ESP32.

## 3.6 ESP32, sterowniki i enkodery

**Czas:** około godziny.

1. Zamocuj sterowniki G2 na tulejach nad silnikami lub przy płycie, z dala od Pi. Silniki są hałaśliwe elektrycznie, więc trzymaj kable silników z dala od kabli sygnałowych i czujników.
2. Połącz wyjścia sterowników (OUTA, OUTB) z przewodami silników (czerwony i czarny). Zapisz, które to lewy i prawy silnik oraz który przewód jest „A", a który „B". Kierunek obrotu ustawisz później w oprogramowaniu.
3. Podłącz sygnały sterujące (PWM, DIR, SLP, FLT, CS) do huba zgodnie z Dodatkiem A.
4. Podłącz kable enkoderów (6 żył): zasilanie i masa enkodera, A i B do huba przez dzielniki.
5. Wgraj na ESP32 testowy program (z 2.5) i sprawdź każdy silnik na podstawce ze stałym napięciem z zasilacza ISDT (nie z akumulatora).

> **Kontrola:** oba silniki reagują na PWM i DIR, oba enkodery zliczają impulsy w odpowiednim kierunku (dodatnie przy jeździe do przodu) po ewentualnej korekcie w oprogramowaniu.

## 3.7 Raspberry Pi i przetwornica 5 V

**Czas:** około godziny. **Pierwsze zasilanie Pi z przetwornicy tylko wtedy, gdy 2.6 zostało zrobione.**

1. Zamocuj Pi na tulejach M2,5 nad płytą. Zostaw dostęp do portów USB, złącza microSD, wentylatora i portów po bokach.
2. Przylutuj przewody od wyjścia przetwornicy 5 V do pinów 5 V i GND na złączu GPIO Pi (zalecane są piny 2 lub 4 dla 5 V i 6 dla GND). Zrób to przewodem o przekroju co najmniej 20 AWG, krótkim.
3. **Nie podłączaj zasilacza USB-C razem z przetwornicą.** Jeśli chcesz testować przy zasilaczu 27 W, odłącz przetwornicę od GPIO.
4. Połącz Pi z ESP32 kablem USB (z portu USB Pi do portu USB-C „USB" na ESP32). Kabel tej samej długości co w robocie, nie zbyt luźny.
5. Podłącz lidar przez adapter USB do Pi, gamepad do drugiego portu USB.

> **Kontrola:** zasilanie przetwornicą: Pi startuje, wentylator się kręci, ESP32 jest rozpoznawane jako urządzenie szeregowe (`ls /dev/ttyACM*`), lidar jako `/dev/ttyUSB*`.

## 3.8 Czujniki: lidar, ToF, IMU, zderzak

**Czas:** 2–3 godziny.

**Lidar.** Zamocuj na słupku (tuleje dystansowe lub aluminiowy pręt) na środku robota **powyżej wszystkich elementów**, tak żeby żadna część robota nie zasłaniała pola 360° na wysokości skanowania. Skan ma być poziomy. Sprawdź w dokumentacji, gdzie jest „przód" lidara (znacznik na obudowie), i wyrównaj do przodu robota. Zaplanuj odstęp od Pi i innych elementów, żeby przewód lidara nie wisiał luźno.

**ToF (4 sztuki).** Zamocuj w dolnej części przodu robota, na wysokości około 4–8 cm nad podłogą (wysoko niewiele widzą, nisko zasłaniają je kółka i zderzak):

- ToF 1 i 2: do przodu, z lekkim rozchyleniem (około ±12° od osi),
- ToF 3 i 4: pod kątem około ±45° do przodu (lewy i prawy przód), żeby widzieć narożniki.

Zadanie ToF: widzieć niskie przeszkody, które lidar (poziom skanowania wyżej) omija: krawędzie mebli, nogi krzeseł, rzeczy leżące na podłodze. Przylutowane piny kierują kabel do tyłu. Każdy moduł ma własny przewód XSHUT do huba.

**IMU.** Zamocuj w pobliżu środka robota, z dala od silników i przewodów prądowych (zakłócenia magnetometru), płasko, osie zgodne z osiami robota. Zapisz, jak jest zorientowany (której osi odpowiada „przód").

**Zderzak.** Z paska pleksi (z odpadu) i pianki PE zrób przedni zderzak: pasek przymocowany do płyty przez elastyczne elementy (pianka), tak żeby pod naciskiem cofał się o kilka milimetrów i naciskał dźwignie mikrowyłączników L i P. Dwa mikrowyłączniki z tyłu (L i P) podobnie, gdyby robot cofając uderzył w przeszkodę. Piankę dociśnij do paska i płyty paskami taśmy dwustronnej lub opaskami.

> **Kontrola:** każdy czujnik przymocowany pewnie, kabel nie dotyka silników ani kół, lidar ma wolny skan, zderzak naciska styki, a po zwolnieniu wraca.

## 3.9 Porządkowanie i przegląd

**Czas:** około godziny.

1. Poprowadź wszystkie przewody, spnij opaskami, zostaw zapas na ruch zderzaka.
2. Oznacz przewody: etykiety lub markerem na końcach (silnik L, silnik P, enkoder L itd.).
3. Przejrzyj całe okablowanie z Dodatkiem A. Dotknij każdego lutu: czy nie ma zimnych lutów.
4. Sprawdź, że żaden przewód nie zahacza o koła.
5. Sprawdź wzrokowo wszystkie połączenia zasilania. Multimetrem: ciągłość i brak zwarcia między plusem a minusem.
6. Wykonaj zdjęcia z każdej strony. Zapisz w dokumentacji, gdzie co jest.

> **Kontrola:** brak zwarcia na szynie zasilania, żaden przewód nie dotyka ruchomych części, zdjęcia zrobione.

## 3.10 Pierwsze uruchomienie na podstawce

**Wszystkie koła w powietrzu.** Podstaw robota na pudełku lub klockach tak, żeby koła i kółko nie dotykały podłoża.

1. **Zasilanie z zasilacza (nie z akumulatora):** ISDT w trybie zasilacza, napięcie 22–24 V, ograniczenie prądu około 1–2 A. Podłącz do gniazda XT60 robota. Włącz wyłącznik.
2. Patrz na wyświetlacz zasilacza: prąd spoczynkowy powinien być kilkaset miliamperów (Pi 5 uruchamiający się i sensory). Jeśli ograniczenie prądu zadziała lub napięcie spada, natychmiast wyłącz.
3. Odczekaj uruchomienie Pi, połącz się przez SSH.
4. Uruchom ESP32 w trybie testowym, sprawdź każdy czujnik: ToF (4 adresy), IMU, mikrowyłączniki, pomiar napięcia (powinien pokazywać napięcie zasilacza).
5. Uruchom silniki bardzo wolno (kilka procent PWM) w obu kierunkach. Kierunek obrotu w przód ustaw w oprogramowaniu (zamiana znaku PWM lub DIR).
6. Sprawdź wyłącznik główny: w trakcie obrotu silników wyłącz, silniki mają się zatrzymać natychmiast.
7. Dopiero po przejściu wszystkiego powyższego zamień zasilacz na akumulator. Pierwsze włączenie z akumulatora rób nadal na podstawce i z ręką przy wyłączniku.

> **Kontrola:** wszystkie czujniki zgłaszają dane, silniki kręcą się w obu kierunkach tak, że „do przodu" oznacza obrót do przodu, wyłącznik zatrzymuje wszystko. Dopiero teraz przejdź do rozdziału 4.
