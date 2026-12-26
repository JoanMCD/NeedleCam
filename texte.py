"""Übersetzungen. Im Programm steht der deutsche Text, er ist hier der Schlüssel. Reihenfolge siehe SPRACHEN.
Neue Sprache: Kürzel in SPRACHEN ergänzen und bei jedem Text eine Zeile anhängen."""

SPRACHEN = ("en", "es", "fr", "ru", "pl")

TEXTE = {
    "Akku {} %": ("Battery {} %", "Batería {} %", "Batterie {} %", "Батарея {} %", "Bateria {} %"),
    "Akku –": ("Battery –", "Batería –", "Batterie –", "Батарея –", "Bateria –"),
    "Automatikfoto, wenn das Bild 3 Sekunden ruhig ist": (
        "Automatic photo when the image is still for 3 seconds", "Foto automática si la imagen está quieta 3 segundos", "Photo automatique si l'image est stable 3 secondes",
        "Автофото, если изображение неподвижно 3 секунды", "Automatyczne zdjęcie, gdy obraz jest nieruchomy przez 3 sekundy"),
    "Automatisch": ("Automatic", "Automático", "Automatique", "Автоматически", "Automatycznie"),
    "Bilder/s": ("fps", "imágenes/s", "images/s", "кадр/с", "kl./s"),
    "Die Kamera wird über WLAN verbunden. Windows-Einstellungen öffnen, um es einzuschalten?": (
        "The camera is connected via Wi-Fi. Open Windows settings to turn it on?",
        "La cámara se conecta por Wi-Fi. ¿Abrir la configuración de Windows para activarlo?",
        "La caméra se connecte en Wi-Fi. Ouvrir les paramètres Windows pour l'activer ?",
        "Камера подключается по Wi-Fi. Открыть параметры Windows, чтобы включить его?",
        "Kamera łączy się przez Wi-Fi. Otworzyć ustawienia Windows, aby je włączyć?"),
    "Dieser Rechner ist nur über WLAN verbunden. Solange das Kamerabild läuft, ist er nicht im Internet und nicht im Heimnetz. Danach wird das WLAN wieder verbunden.": (
        "This computer is connected via Wi-Fi only. While the camera is streaming it has no internet and no home network. Your Wi-Fi is reconnected afterwards.",
        "Este equipo solo está conectado por Wi-Fi. Mientras la cámara transmite, no tendrá Internet ni red local. Después se vuelve a conectar el Wi-Fi.",
        "Cet ordinateur est connecté uniquement en Wi-Fi. Pendant la diffusion de la caméra, il n'a ni Internet ni réseau local. Le Wi-Fi est ensuite reconnecté.",
        "Этот компьютер подключён только по Wi-Fi. Пока идёт изображение с камеры, интернет и домашняя сеть недоступны. Затем Wi-Fi подключится снова.",
        "Ten komputer jest połączony tylko przez Wi-Fi. Podczas pracy kamery nie ma dostępu do internetu ani sieci domowej. Potem Wi-Fi połączy się ponownie."),
    "Drehen": ("Rotate", "Girar", "Pivoter", "Повернуть", "Obróć"),
    "Drehungsausgleich (Lagesensor)": (
        "Keep image upright (motion sensor)", "Mantener la imagen derecha (sensor de posición)", "Garder l'image droite (capteur de position)",
        "Держать изображение ровно (датчик положения)", "Utrzymuj obraz w pionie (czujnik położenia)"),
    "Es fehlt etwas auf diesem System: {}": (
        "Something is missing on this system: {}", "Falta algo en este sistema: {}", "Il manque quelque chose sur ce système : {}",
        "В системе чего-то не хватает: {}", "W tym systemie czegoś brakuje: {}"),
    "Fehler: {}": ("Error: {}", "Error: {}", "Erreur : {}", "Ошибка: {}", "Błąd: {}"),
    "Foto nicht gespeichert: {}": (
        "Photo not saved: {}", "Foto no guardada: {}", "Photo non enregistrée : {}", "Фото не сохранено: {}", "Nie zapisano zdjęcia: {}"),
    "Foto (Automatik an)": ("Photo (auto on)", "Foto (auto activado)", "Photo (auto activé)", "Фото (авто вкл.)", "Zdjęcie (auto wł.)"),
    "Lagezeiger (Stellung des Tasters)": (
        "Orientation arrow (button position)", "Flecha de orientación (posición del botón)", "Flèche d'orientation (position du bouton)",
        "Стрелка положения (где кнопка)", "Strzałka położenia (gdzie jest przycisk)"),
    "Gespeichert: {}": ("Saved: {}", "Guardado: {}", "Enregistré : {}", "Сохранено: {}", "Zapisano: {}"),
    "Ja": ("Yes", "Sí", "Oui", "Да", "Tak"),
    "Kamera antwortet nicht mehr.": (
        "Camera stopped responding.", "La cámara ya no responde.", "La caméra ne répond plus.", "Камера больше не отвечает.", "Kamera przestała odpowiadać."),
    "Kamera gefunden, verbinde …": (
        "Camera found, connecting …", "Cámara encontrada, conectando …", "Caméra trouvée, connexion …", "Камера найдена, подключение …", "Znaleziono kamerę, łączenie …"),
    "Kamera geweckt, warte auf ihr WLAN. Ist noch ein Handy oder anderer Rechner mit ihr verbunden?": (
        "Camera woken up, waiting for its Wi-Fi. Is a phone or another computer still connected to it?",
        "Cámara activada, esperando su Wi-Fi. ¿Hay otro móvil u ordenador conectado a ella?",
        "Caméra réveillée, en attente de son Wi-Fi. Un téléphone ou un autre ordinateur y est-il encore connecté ?",
        "Камера включена, ожидание её Wi-Fi. Не подключён ли к ней телефон или другой компьютер?",
        "Kamera wybudzona, oczekiwanie na jej Wi-Fi. Czy jest z nią połączony telefon lub inny komputer?"),
    "Kein Livebild, kein Foto.": (
        "No live image, no photo.", "Sin imagen en directo no hay foto.", "Pas d'image en direct, pas de photo.",
        "Нет изображения — нет фото.", "Brak obrazu na żywo, brak zdjęcia."),
    "Kein Netzwerkkabel. Ohne Zustimmung wird das WLAN nicht getrennt.": (
        "No network cable. Wi-Fi is not disconnected without your consent.",
        "No hay cable de red. El Wi-Fi no se desconecta sin tu permiso.",
        "Pas de câble réseau. Le Wi-Fi n'est pas déconnecté sans votre accord.",
        "Нет сетевого кабеля. Wi-Fi не отключается без вашего согласия.",
        "Brak kabla sieciowego. Wi-Fi nie zostanie rozłączone bez Twojej zgody."),
    "Kein WLAN-Adapter gefunden oder WLAN ausgeschaltet.": (
        "No Wi-Fi adapter found, or Wi-Fi is off.", "No hay adaptador Wi-Fi o el Wi-Fi está desactivado.",
        "Aucun adaptateur Wi-Fi trouvé, ou Wi-Fi désactivé.", "Адаптер Wi-Fi не найден или Wi-Fi выключен.",
        "Nie znaleziono karty Wi-Fi lub Wi-Fi jest wyłączone."),
    "Licht": ("Light", "Luz", "Lumière", "Свет", "Światło"),
    "NeedleCam läuft schon.": (
        "NeedleCam is already running.", "NeedleCam ya está en ejecución.", "NeedleCam est déjà ouvert.", "NeedleCam уже запущена.", "NeedleCam już działa."),
    "Nein": ("No", "No", "Non", "Нет", "Nie"),
    "Neue Kamera gefunden: {}": (
        "New camera found: {}", "Nueva cámara encontrada: {}", "Nouvelle caméra trouvée : {}", "Найдена новая камера: {}", "Znaleziono nową kamerę: {}"),
    "Verbindung fehlgeschlagen, neuer Versuch … Die Kamera nimmt nur ein Gerät an. Hilft nichts: andere Apps schließen, Kamera aus- und einschalten.": (
        "Connection failed, retrying … The camera accepts one device only. If this persists, close other apps and power-cycle the camera.",
        "Error de conexión, reintentando … La cámara solo admite un dispositivo. Si persiste, cierra otras apps y apaga y enciende la cámara.",
        "Échec de la connexion, nouvel essai … La caméra n'accepte qu'un seul appareil. Si cela persiste, fermez les autres applis et redémarrez la caméra.",
        "Не удалось подключиться, повтор … Камера принимает только одно устройство. Если не помогает, закройте другие приложения и перезапустите камеру.",
        "Połączenie nieudane, ponawianie … Kamera obsługuje tylko jedno urządzenie. Jeśli to nie pomaga, zamknij inne aplikacje i włącz kamerę ponownie."),
    "Verbunden, warte auf Bild …": (
        "Connected, waiting for image …", "Conectado, esperando imagen …", "Connecté, en attente de l'image …", "Подключено, ожидание изображения …", "Połączono, oczekiwanie na obraz …"),
    "Verzeichnis öffnen": ("Open folder", "Abrir carpeta", "Ouvrir le dossier", "Открыть папку", "Otwórz folder"),
    "Vollbild": ("Full screen", "Pantalla completa", "Plein écran", "Во весь экран", "Pełny ekran"),
    "WLAN für die Kamera benutzen?": (
        "Use Wi-Fi for the camera?", "¿Usar el Wi-Fi para la cámara?", "Utiliser le Wi-Fi pour la caméra ?", "Использовать Wi-Fi для камеры?", "Użyć Wi-Fi do kamery?"),
    "WLAN ist ausgeschaltet": ("Wi-Fi is off", "El Wi-Fi está desactivado", "Le Wi-Fi est désactivé", "Wi-Fi выключен", "Wi-Fi jest wyłączone"),
    "WLAN ist ausgeschaltet. Bitte einschalten.": (
        "Wi-Fi is off. Please turn it on.", "El Wi-Fi está desactivado. Actívalo.", "Le Wi-Fi est désactivé. Veuillez l'activer.",
        "Wi-Fi выключен. Включите его.", "Wi-Fi jest wyłączone. Włącz je."),
    "Warte auf {}. Bitte den Taster ca. 2 Sekunden drücken.": (
        "Waiting for {}. Please hold the camera button for about 2 seconds.",
        "Esperando a {}. Mantén pulsado el botón de la cámara unos 2 segundos.",
        "En attente de {}. Appuyez environ 2 secondes sur le bouton de la caméra.",
        "Поиск: {}. Удерживайте кнопку камеры около 2 секунд.",
        "Wyszukiwanie: {}. Przytrzymaj przycisk kamery przez około 2 sekundy."),
    "Wecken per Bluetooth fehlgeschlagen, neuer Versuch …": (
        "Bluetooth wake-up failed, retrying …", "No se pudo activar por Bluetooth, reintentando …", "Échec du réveil par Bluetooth, nouvel essai …",
        "Не удалось включить камеру по Bluetooth, повтор …", "Wybudzenie przez Bluetooth nieudane, ponawianie …"),
    "Windows gibt die WLAN-Liste nicht frei (Standortfreigabe fehlt).": (
        "Windows does not provide the Wi-Fi list (location permission missing).",
        "Windows no facilita la lista de redes Wi-Fi (falta el permiso de ubicación).",
        "Windows ne fournit pas la liste Wi-Fi (autorisation de localisation manquante).",
        "Windows не даёт список сетей Wi-Fi (нет доступа к местоположению).",
        "Windows nie udostępnia listy sieci Wi-Fi (brak zgody na lokalizację)."),
    "Windows zeigt Programmen die WLAN-Liste nur mit Standortfreigabe. Bitte dort „Standortdienste“ und „Desktop-Apps den Zugriff auf den Standort erlauben“ einschalten. Der Standort selbst wird nicht benutzt.": (
        "Windows only shows the Wi-Fi list to programs with location permission. Please turn on location services and location access for desktop apps there. The location itself is not used.",
        "Windows solo muestra la lista de redes Wi-Fi a programas con permiso de ubicación. Activa allí los servicios de ubicación y el acceso para aplicaciones de escritorio. La ubicación en sí no se utiliza.",
        "Windows n'affiche la liste Wi-Fi qu'aux programmes autorisés à accéder à la position. Activez-y le service de localisation et l'accès pour les applications de bureau. La position elle-même n'est pas utilisée.",
        "Windows показывает список сетей Wi-Fi только программам с доступом к местоположению. Включите там службы определения местоположения и доступ для классических приложений. Само местоположение не используется.",
        "Windows pokazuje listę sieci Wi-Fi tylko programom z dostępem do lokalizacji. Włącz tam usługi lokalizacji i dostęp dla aplikacji klasycznych. Sama lokalizacja nie jest używana."),
    "Windows-Einstellungen öffnen?": (
        "Open Windows settings?", "¿Abrir la configuración de Windows?", "Ouvrir les paramètres Windows ?", "Открыть параметры Windows?", "Otworzyć ustawienia Windows?"),
    "eine Kamera": ("a camera", "una cámara", "une caméra", "камера", "kamera"),
    "{} per Bluetooth gefunden, WLAN wird geweckt …": (
        "{} found via Bluetooth, waking up its Wi-Fi …", "{} encontrada por Bluetooth, activando su Wi-Fi …", "{} trouvée par Bluetooth, réveil de son Wi-Fi …",
        "{}: найдена по Bluetooth, включается Wi-Fi …", "{}: znaleziono przez Bluetooth, włączanie Wi-Fi …"),
    "Foto (Leertaste)": (
        "Photo (space bar)",
        "Foto (espacio)",
        "Photo (espace)",
        "Фото (пробел)",
        "Zdjęcie (spacja)"),
    "Hast du gerade deine Kamera eingeschaltet? Dann ist sie das. Den Namen musst du nicht kennen, er steht nicht auf dem Gerät.": (
        "Did you just switch on your camera? Then this is it. You don't need to know the name, it is not printed on the device.",
        "¿Acabas de encender tu cámara? Entonces es esta. No necesitas conocer el nombre, no figura en el aparato.",
        "Vous venez d'allumer votre caméra ? Alors c'est elle. Inutile de connaître son nom, il n'est pas indiqué sur l'appareil.",
        "Вы только что включили свою камеру? Значит, это она. Имя знать не нужно, на устройстве оно не указано.",
        "Czy właśnie włączono Twoją kamerę? To ona. Nazwy nie trzeba znać, nie ma jej na urządzeniu."),
    "Signal: stark, sie liegt ganz in der Nähe.": (
        "Signal: strong, it is very close.",
        "Señal: fuerte, está muy cerca.",
        "Signal : fort, elle est tout près.",
        "Сигнал: сильный, она совсем рядом.",
        "Sygnał: silny, jest bardzo blisko."),
    "Signal: mittel.": (
        "Signal: medium.",
        "Señal: media.",
        "Signal : moyen.",
        "Сигнал: средний.",
        "Sygnał: średni."),
    "Signal: schwach, sie ist weiter weg. Vielleicht gehört sie jemand anderem.": (
        "Signal: weak, it is further away. It may belong to someone else.",
        "Señal: débil, está más lejos. Quizá sea de otra persona.",
        "Signal : faible, elle est plus loin. Elle appartient peut-être à quelqu'un d'autre.",
        "Сигнал: слабый, она далеко. Возможно, это чужая камера.",
        "Sygnał: słaby, jest dalej. Może należeć do kogoś innego."),
    "Bei Ja wird sie verbunden und gemerkt. Unter ☰ Einstellungen kannst du ihr einen Namen geben oder sie wieder vergessen.": (
        "If yes, it is connected and remembered. Under ☰ Settings you can name it or forget it again.",
        "Si respondes que sí, se conecta y se recuerda. En ☰ Ajustes puedes ponerle nombre u olvidarla.",
        "Si oui, elle est connectée et mémorisée. ☰ Paramètres permet de la nommer ou de l'oublier.",
        "Если да, она будет подключена и запомнена. В ☰ «Настройки» её можно назвать или забыть.",
        "Jeśli tak, zostanie połączona i zapamiętana. W ☰ Ustawienia można nadać jej nazwę lub ją zapomnieć."),
    "Kamera benennen …": (
        "Name camera …",
        "Poner nombre a la cámara …",
        "Nommer la caméra …",
        "Назвать камеру …",
        "Nazwij kamerę …"),
    "Kamera vergessen": (
        "Forget camera",
        "Olvidar cámara",
        "Oublier la caméra",
        "Забыть камеру",
        "Zapomnij kamerę"),
    "Ton beim Foto": (
        "Shutter sound",
        "Sonido al hacer la foto",
        "Son du déclencheur",
        "Звук затвора",
        "Dźwięk migawki"),
    "Name für {}:": (
        "Name for {}:",
        "Nombre para {}:",
        "Nom pour {} :",
        "Имя для {}:",
        "Nazwa dla {}:"),
    "Öffnen": (
        "Open",
        "Abrir",
        "Ouvrir",
        "Открыть",
        "Otwórz"),
    "Nach links drehen": (
        "Rotate left",
        "Girar a la izquierda",
        "Pivoter à gauche",
        "Повернуть влево",
        "Obróć w lewo"),
    "Nach rechts drehen": (
        "Rotate right",
        "Girar a la derecha",
        "Pivoter à droite",
        "Повернуть вправо",
        "Obróć w prawo"),
    "Spiegeln": (
        "Mirror",
        "Reflejar",
        "Retourner",
        "Отразить",
        "Odbij w poziomie"),
    "Ausschneiden": (
        "Cut",
        "Cortar",
        "Couper",
        "Вырезать",
        "Wytnij"),
    "Kopieren": (
        "Copy",
        "Copiar",
        "Copier",
        "Копировать",
        "Kopiuj"),
    "Umbenennen …": (
        "Rename …",
        "Cambiar nombre …",
        "Renommer …",
        "Переименовать …",
        "Zmień nazwę …"),
    "Löschen": (
        "Delete",
        "Eliminar",
        "Supprimer",
        "Удалить",
        "Usuń"),
    "Neuer Name:": (
        "New name:",
        "Nuevo nombre:",
        "Nouveau nom :",
        "Новое имя:",
        "Nowa nazwa:"),
    "Den Namen gibt es schon: {}": (
        "This name already exists: {}",
        "Ese nombre ya existe: {}",
        "Ce nom existe déjà : {}",
        "Такое имя уже есть: {}",
        "Ta nazwa już istnieje: {}"),
    "Im Papierkorb: {}": (
        "In the trash: {}",
        "En la papelera: {}",
        "Dans la corbeille : {}",
        "В корзине: {}",
        "W koszu: {}"),
    "Löschen ging nicht: {}": (
        "Could not delete: {}",
        "No se pudo eliminar: {}",
        "Suppression impossible : {}",
        "Не удалось удалить: {}",
        "Nie można usunąć: {}"),
    "Ausgeschnitten: {}. Jetzt im Zielordner einfügen.": (
        "Cut: {}. Now paste it in the target folder.",
        "Cortado: {}. Ahora pégalo en la carpeta de destino.",
        "Coupé : {}. Collez-le maintenant dans le dossier cible.",
        "Вырезано: {}. Теперь вставьте в нужную папку.",
        "Wycięto: {}. Teraz wklej w folderze docelowym."),
    "Kopiert: {}": (
        "Copied: {}",
        "Copiado: {}",
        "Copié : {}",
        "Скопировано: {}",
        "Skopiowano: {}"),
    "Über NeedleCam …": (
        "About NeedleCam …",
        "Acerca de NeedleCam …",
        "À propos de NeedleCam …",
        "О программе NeedleCam …",
        "O programie NeedleCam …"),
    "Viewer für WLAN-Nadelkameras zur technischen Inspektion. Kein Medizinprodukt.": (
        "Viewer for Wi-Fi needle cameras for technical inspection. Not a medical device.",
        "Visor para cámaras de aguja Wi-Fi para inspección técnica. No es un producto sanitario.",
        "Visionneuse pour caméras aiguille Wi-Fi destinée à l'inspection technique. Ce n'est pas un dispositif médical.",
        "Просмотр изображения с игольчатых Wi-Fi камер для технического осмотра. Не является медицинским изделием.",
        "Podgląd z igłowych kamer Wi-Fi do inspekcji technicznej. To nie jest wyrób medyczny."),
    "Kostenlos für private und andere nicht gewerbliche Nutzung. Gewerbliche Nutzung ist nicht erlaubt.": (
        "Free for private and other noncommercial use. Commercial use is not permitted.",
        "Gratis para uso privado y otros usos no comerciales. No se permite el uso comercial.",
        "Gratuit pour un usage privé et tout autre usage non commercial. L'usage commercial n'est pas autorisé.",
        "Бесплатно для личного и другого некоммерческого использования. Коммерческое использование запрещено.",
        "Bezpłatnie do użytku prywatnego i innego niekomercyjnego. Użytek komercyjny jest niedozwolony."),
    "Lizenz: {}": (
        "License: {}",
        "Licencia: {}",
        "Licence : {}",
        "Лицензия: {}",
        "Licencja: {}"),
    "Lizenz anzeigen": (
        "Show license",
        "Mostrar licencia",
        "Afficher la licence",
        "Показать лицензию",
        "Pokaż licencję"),
    "Einstellungen …": (
        "Settings …",
        "Ajustes …",
        "Paramètres …",
        "Настройки …",
        "Ustawienia …"),
    "Schließen": (
        "Close",
        "Cerrar",
        "Fermer",
        "Закрыть",
        "Zamknij"),
    "Bild und Foto": (
        "Image and photo",
        "Imagen y foto",
        "Image et photo",
        "Изображение и фото",
        "Obraz i zdjęcia"),
    "Meine Kameras": (
        "My cameras",
        "Mis cámaras",
        "Mes caméras",
        "Мои камеры",
        "Moje kamery"),
    "Kamera aus": (
        "Camera off",
        "Apagar cámara",
        "Éteindre caméra",
        "Выкл. камеру",
        "Wyłącz kamerę"),
    "Verbinden": (
        "Connect",
        "Conectar",
        "Connecter",
        "Подключить",
        "Połącz"),
    "nie": (
        "never",
        "nunca",
        "jamais",
        "никогда",
        "nigdy"),
    "nach {} Minuten": (
        "after {} minutes",
        "tras {} minutos",
        "après {} minutes",
        "через {} мин.",
        "po {} min"),
    "Kamera ausschalten, wenn sie still liegt": (
        "Switch camera off when it lies still",
        "Apagar la cámara si no se mueve",
        "Éteindre la caméra si elle ne bouge pas",
        "Выключать камеру, если она неподвижна",
        "Wyłącz kamerę, gdy leży nieruchomo"),
    "Trennt die Kamera. Sie schaltet sich dann in etwa 3 Minuten selbst aus.": (
        "Disconnects the camera. It then switches itself off in about 3 minutes.",
        "Desconecta la cámara. Después se apaga sola en unos 3 minutos.",
        "Déconnecte la caméra. Elle s'éteint ensuite seule après environ 3 minutes.",
        "Отключает связь с камерой. Затем она сама выключится примерно через 3 минуты.",
        "Rozłącza kamerę. Potem wyłączy się sama po około 3 minutach."),
    "Getrennt. Die Kamera schaltet sich in etwa 3 Minuten selbst aus. Weiter geht es mit „Verbinden“ oder von selbst nach 3,5 Minuten.": (
        "Disconnected. The camera switches itself off in about 3 minutes. Continues with “Connect” or by itself after 3.5 minutes.",
        "Desconectada. La cámara se apaga sola en unos 3 minutos. Continúa con «Conectar» o por sí solo tras 3,5 minutos.",
        "Déconnectée. La caméra s'éteint seule dans environ 3 minutes. Reprise avec « Connecter » ou d'elle-même après 3,5 minutes.",
        "Связь отключена. Камера сама выключится примерно через 3 минуты. Продолжение по кнопке «Подключить» или автоматически через 3,5 минуты.",
        "Rozłączono. Kamera wyłączy się sama po około 3 minutach. Wznowienie przyciskiem „Połącz” lub samoczynnie po 3,5 minuty."),
    "Die Kamera lag {} Minuten still.": (
        "The camera lay still for {} minutes.",
        "La cámara estuvo {} minutos sin moverse.",
        "La caméra est restée immobile {} minutes.",
        "Камера не двигалась {} мин.",
        "Kamera leżała nieruchomo {} min."),
    "Die Kamera liegt still und wird gleich getrennt. Zum Weitermachen kurz bewegen.": (
        "The camera is lying still and will be disconnected soon. Move it briefly to continue.",
        "La cámara no se mueve y se desconectará enseguida. Muévela un poco para continuar.",
        "La caméra ne bouge pas et va être déconnectée. Bougez-la un peu pour continuer.",
        "Камера неподвижна и скоро будет отключена. Чтобы продолжить, слегка подвигайте её.",
        "Kamera leży nieruchomo i zaraz zostanie rozłączona. Porusz nią, aby kontynuować."),
    "Der Lagesensor erkennt, ob die Kamera bewegt wird. Fotos, Licht und Drehen zählen auch als Benutzung. In einer Halterung besser „nie“ wählen.": (
        "The motion sensor detects whether the camera is moved. Photos, light and rotating also count as use. If the camera is in a holder, better choose “never”.",
        "El sensor de posición detecta si la cámara se mueve. Las fotos, la luz y el giro también cuentan como uso. Si está en un soporte, mejor elige «nunca».",
        "Le capteur de position détecte si la caméra bouge. Photos, lumière et rotation comptent aussi comme utilisation. Sur un support, choisissez plutôt « jamais ».",
        "Датчик положения определяет, двигается ли камера. Фото, свет и поворот тоже считаются использованием. Если камера в держателе, лучше выбрать «никогда».",
        "Czujnik położenia wykrywa, czy kamera się porusza. Zdjęcia, światło i obracanie też liczą się jako użycie. W uchwycie lepiej wybrać „nigdy”."),
    "Foto {}   Klick oder Esc: zurück zum Livebild": (
        "Photo {}   Click or Esc: back to live image",
        "Foto {}   Clic o Esc: volver a la imagen en directo",
        "Photo {}   Clic ou Échap : retour à l'image en direct",
        "Фото {}   Щелчок или Esc: назад к живому изображению",
        "Zdjęcie {}   Kliknięcie lub Esc: powrót do obrazu na żywo"),
}


def uebersetzer(kuerzel):
    """Funktion Text -> Übersetzung. Unbekannte Sprachen bekommen Englisch."""
    if kuerzel == "de":
        return lambda s: s
    i = SPRACHEN.index(kuerzel) if kuerzel in SPRACHEN else 0
    return lambda s: TEXTE[s][i]
