# Serbian version of the docs, written to docs/sr/. Not a script of its own: bin/generate-docs.py runs
# this file after the English pages, with all of its helpers (page, h2, c, code, note, pipe, chapter, ...)
# and LANG = "sr" already set. Keep the section ids (h2's first argument) the same as in English, so the
# language link lands on the same section. Write it as a Serbian text, not a word-for-word translation.

UI["sr"] = {"site": "Inventory System dokumentacija", "copy": "Kopiraj", "note": "Napomena", "tip": "Savet", "warn": "Pažnja",
            "menu": "Prikaži teme", "search": "Pretraži dokumentaciju…", "search_label": "Pretraži dokumentaciju (Ctrl+K)", "theme": "Promeni temu",
            "topics": "Teme", "gh": "Izvorni kod na GitHubu", "crumbs": "Putanja", "prev": "Prethodno", "next": "Sledeće",
            "toc": "Na ovoj stranici", "modified": "Poslednja izmena", "enlarge": "Uvećaj dijagram",
            "months": ["januara", "februara", "marta", "aprila", "maja", "juna", "jula", "avgusta", "septembra", "oktobra", "novembra", "decembra"]}

TITLE = {
    "introduction.html": "Uvod",
    "getting-started.html": "Prvi koraci",
    "docker.html": "Pokretanje uz Docker",
    "docker-performance.html": "Zašto je Docker bio spor",
    "local-setup.html": "Pokretanje bez Dockera",
    "environment-variables.html": "Promenljive okruženja",
    "architecture.html": "Arhitektura",
    "architecture-docker.html": "Uz Docker",
    "architecture-virtualmin.html": "Direktno na serveru, uz Virtualmin",
    "basic-slim-setup.html": "Osnove Slim aplikacije",
    "slimphp-installation.html": "Instalacija i prva ruta",
    "project-structure.html": "Struktura projekta",
    "decoupling.html": "Razbijanje index.php",
    "layers.html": "Kontroleri, servisi i repozitorijumi",
    "api-documentation.html": "Dokumentacija API-ja",
    "swagger-php.html": "SwaggerPHP korak po korak",
    "swagger-ui.html": "Rad sa Swagger UI-jem",
    "dashboard.html": "Admin panel",
    "security.html": "Bezbednost",
    "deployment.html": "Postavljanje na server",
    "deploy-build-script.html": "Pomoću build skripte",
    "build-script.html": "Build skripta red po red",
    "deploy-docker.html": "Docker na VPS-u",
    "phpunit.html": "PHPUnit",
    "read-more.html": "Za dalje čitanje",
}

SR_LABELS.update({
    # names and notes in the boxes
    "User's device": "Uređaj korisnika", "Web browser": "Veb pregledač", "workers and employers": "radnici i poslodavci",
    "InSystem app": "Aplikacija InSystem", "Admin's computer": "Računar admina", "Admin panel": "Admin panel",
    "Frontend host": "Hosting frontenda", "a VPS with Docker": "VPS sa Dockerom", "serves the admin panel": "isporučuje admin panel",
    "the Slim REST API": "Slim REST API", "data in a Docker volume": "podaci u Docker volumenu",
    "Your computer": "Vaš računar", "Project folder: public/ served by nginx, the rest built into PHP": "Folder projekta: public/ čita nginx, ostatak je ugrađen u PHP",
    "Ubuntu, Debian or Rocky Linux": "Ubuntu, Debian ili Rocky Linux", "admin UI on port 10000": "panel na portu 10000",
    "system service, no open port": "sistemski servis, port zatvoren", "Code in public_html": "Kod u public_html",
    # lines
    "reminders": "podsetnici", "emails": "mejlovi", "files": "fajlovi", "loads the app": "učitava aplikaciju",
    # titles and captions
    "UML deployment diagram of the inventory system": "UML dijagram raspoređivanja inventory sistema",
    "The whole system. Arrows point from the side that opens the connection.": "Ceo sistem. Strelica kreće od strane koja otvara vezu.",
    "UML deployment diagram of the system on a developer's computer": "UML dijagram raspoređivanja sistema na računaru programera",
    "The same system on one computer, for development. Arrows point from the side that opens the connection.": "Isti sistem na jednom računaru, za razvoj. Strelica kreće od strane koja otvara vezu.",
    "UML deployment diagram of the inventory system on a server managed with Virtualmin": "UML dijagram raspoređivanja inventory sistema na serveru kojim se upravlja kroz Virtualmin",
    "The same system on one server managed with Virtualmin, without Docker. Arrows point from the side that opens the connection.": "Isti sistem na jednom serveru sa Virtualminom, bez Dockera. Strelica kreće od strane koja otvara vezu.",
})

# ================================================================== pages
page("introduction.html", f'''
{h2("overview", "Ukratko")}
<p>Ovo je dokumentacija za backend jednog veb sistema za inventar: REST API napisan u PHP-u, na Slim frejmvorku. Firme čuvaju opremu po prostorijama, radnici su raspoređeni u timove, a timovi rade popis tako što svaki predmet potvrde skeniranjem njegovog QR koda.</p>
<div class="stack">
{"".join(f'<div>{logo(l)}<span>{n}</span></div>' for l, n in [("php","PHP 8.2"),("slim","Slim 4"),("mariadb","MariaDB 11.4"),("docker","Docker"),("nginx","nginx"),("composer","Composer"),("swagger","Swagger UI"),("jsonwebtokens","JWT"),("firebase","Firebase"),("phpunit","PHPUnit"),("html5","HTML"),("javascript","JavaScript")])}
</div>
{h2("about", "O čemu je reč")}
<p>Ovde ćete saznati kako je projekat sklopljen i kako da ga sami pokrenete: kako se stek podiže uz Docker i podešava, kako izgleda Slim aplikacija podeljena na slojeve, kako se API dokumentuje pomoću swagger-php-a, kako se pišu unit testovi i kako se priprema build za postavljanje na server.</p>
<p>Svako poglavlje objašnjava i zašto se nešto radi, a ne samo kako. Možete čitati redom ili odmah skočiti na temu koja vam treba.</p>
{chapter([("getting-started.html","docker","Pokrenite projekat uz Docker ili na sopstvenoj PHP instalaciji."),("architecture.html","layout","Mašine na kojima sistem radi, uz Docker ili uz Virtualmin, kao UML dijagrami."),("basic-slim-setup.html","slim","Od jednog index.php do Slim aplikacije u slojevima."),("api-documentation.html","swagger","Anotacije, živa OpenAPI specifikacija i Swagger UI."),("dashboard.html","layout","Kontrolni panel za administratore: token, API referenca, linkovi."),("security.html","shield","Ko sme šta da pozove i kako API i server drže sve ostale napolju."),("deployment.html","box","Postavljanje API-ja na server, build skriptom ili uz Docker."),("phpunit.html","phpunit","Pisanje i pokretanje unit testova."),("read-more.html","book","Zvanična dokumentacija alata koje koristimo.")])}
{h2("upgrading", "Nadogradnja")}
<p>Ako samo želite da isprobate projekat, instalirajte tačno one verzije koje su zapisane u {c("composer.lock")} i pratite <a href="getting-started.html">Prve korake</a>.</p>
{code("bash", "composer install")}
<p>Ako želite da nadogradite zavisnosti, napravite kopiju projekta i nadograđujte paket po paket, pokrećući aplikaciju posle svakog koraka. Za sam PHP pogledajte <a href="https://php.watch/versions">PHP Watch</a>, za Slim <a href="https://www.slimframework.com/docs/v4/start/upgrade.html">uputstvo za nadogradnju</a>, a za sve ostalo <a href="https://packagist.org/">Packagist</a> ili repozitorijum paketa.</p>
{h2("legal-note", "Pravna napomena")}
<p>Dokumentacija je napisana za studente VTŠ Subotica, za predmete kao što su Veb programiranje i Napredno veb programiranje, i deo je završnog rada. Slobodno je koristite i delite. Kod je objavljen pod licencom <a href="{REPO}/blob/insys-refresh/LICENSE">GPLv3</a>.</p>
<p>Frontend je zaseban React projekat: <a href="https://github.com/cofi333/inventory-system-frontend">inventory-system-frontend</a>.</p>
''')

page("getting-started.html", f'''
<p>Pripremite razvojno okruženje i pokrenite API na svom računaru.</p>
{h2("what-this-covers", "Šta ovde nalazite")}
{chapter([("docker.html","docker","Preporučeni način: nginx, PHP i MariaDB u kontejnerima."),("docker-performance.html","clock","Mala detektivska priča: zašto su zahtevi trajali 350 ms i kako smo to rešili."),("local-setup.html","apache","Sopstvena PHP instalacija, ugrađeni server ili Apache."),("environment-variables.html","php","Podešavanja i tajne u .env fajlu.")])}
''')

page("docker.html", f'''
<p>Docker pokreće sve što je API-ju potrebno u kontejnerima, pa na računar ne morate da instalirate ni PHP, ni veb server, ni bazu. Ceo tim radi sa istim verzijama, a na serveru radi isto ono što ste isprobali na laptopu.</p>
{pipe([("browser","Pregledač","localhost:8000"),("nginx","nginx","isporučuje public/"),("php","PHP-FPM 8.2","izvršava index.php"),("mariadb","MariaDB 11.4","baza podataka")])}
{h2("two-stacks", "Dva steka: za razvoj i za produkciju")}
<p>Kontejneri su opisani u dva Compose fajla. Oba pokreću iste programe, ali su podešeni za različite poslove:</p>
<div class="tbl"><table>
<thead><tr><th></th><th>{c("compose.dev.yaml")}: vaš računar</th><th>{c("compose.yaml")}: server</th></tr></thead>
<tbody>
<tr><td>Cilj</td><td>Da se brzo menja i da se lako zaviri unutra</td><td>Da može bezbedno da radi na internetu</td></tr>
<tr><td>{c("public/")} (admin panel, Swagger UI)</td><td>nginx ga čita pravo iz vašeg foldera: izmenite, osvežite, gotovo</td><td>Kopira se u nginx image prilikom builda</td></tr>
<tr><td>PHP kod</td><td colspan="2">Kopira se u PHP image prilikom builda, u oba steka (<a href="docker-performance.html">zašto</a>)</td></tr>
<tr><td>Port baze</td><td>Otvoren na {c("127.0.0.1:3306")}, za klijent baze</td><td>Uopšte nije objavljen</td></tr>
<tr><td>phpMyAdmin</td><td>Kreće zajedno sa stekom, na {c("127.0.0.1:8080")}</td><td>Kreće samo kada ga zatražite</td></tr>
<tr><td>Razvojni paketi (PHPUnit)</td><td>Instalirani</td><td>Izostavljeni</td></tr>
<tr><td>Posle pada ili restarta</td><td>Ostaje ugašen dok ga ne pokrenete</td><td>Sam se ponovo pokreće</td></tr>
</tbody></table></div>
<p>Na ovoj stranici koristimo stek za razvoj. Produkcijski je opisan u poglavlju <a href="deploy-docker.html">Docker na VPS-u</a>.</p>
{h2("1-install-docker", "1. Instalirajte Docker")}
<p>Instalirajte <a href="https://docs.docker.com/get-started/get-docker/">Docker Desktop</a> i proverite da je pokrenut (kada je spreman, kit na ikonici u taskbaru prestaje da se pomera).</p>
{h2("2-create-env", "2. Napravite .env fajl")}
<p>Iskopirajte {c(".env.example")} u {c(".env")} i popunite ga (pogledajte <a href="environment-variables.html">Promenljive okruženja</a>). Za Docker, podešavanja baze moraju da pokazuju na MariaDB kontejner:</p>
{code("ini", "COMPOSE_FILE=compose.dev.yaml\nDB_DRIVER=mysql\nDB_HOST=mariadb\nDB_CHARSET=utf8mb4\nDB_USER=inventory\nLOCAL_STORAGE_URL=/var/www/html/public/")}
<p>Dva reda zaslužuju objašnjenje:</p>
<ul>
<li><b>{c("COMPOSE_FILE=compose.dev.yaml")}</b> govori Docker Compose-u koji fajl da koristi. Bez njega {c("docker compose")} traži {c("compose.yaml")}, a to je produkcijski stek. Sa njim možete da kucate kratke komande sa ove stranice, bez dodavanja {c("-f compose.dev.yaml")} svaki put. Compose ovaj red sam čita iz {c(".env")}, a PHP ga ignoriše.</li>
<li><b>{c("DB_HOST=mariadb")}</b>: unutar Dockera kontejneri se pronalaze po imenu servisa, pa PHP kontejner bazu nalazi na adresi {c("mariadb")}, a ne {c("localhost")}. Za PHP bi {c("localhost")} značio njegov sopstveni kontejner, a tu baza ne radi.</li>
</ul>
<p>Compose čita iste vrednosti {c("DB_NAME")}, {c("DB_USER")} i {c("DB_PASSWORD")} da bi napravio bazu i korisnika, tako da ih podešavate samo jednom. Ne koristite {c("root")} kao korisnika: aplikacija treba da ima samo ona prava koja su joj zaista potrebna. Fajl Firebase servisnog naloga, {c("firebase.json")}, stavite pored {c(".env")}.</p>
{h2("3-database", "3. Dodajte bazu")}
<p>U repozitorijumu nema šeme baze. Stavite {c(".sql")} dump u {c("docker/mariadb/init/")} i MariaDB će ga uvesti pri prvom pokretanju.</p>
{note(f"Dump se uvozi samo u prazan volumen baze. Ako želite da ga uvezete ponovo, obrišite volumen komandom {c('docker compose down -v')}. Time brišete sve podatke iz lokalne baze.")}
{h2("4-start", "4. Napravite build i pokrenite")}
{code("bash", "docker compose up -d --build")}
<p>{c("--build")} najpre pravi PHP image: Docker u njega kopira projekat, a Composer tamo instalira pakete, za istu verziju PHP-a koju koristi aplikacija. {c("-d")} pokreće kontejnere u pozadini, pa vam terminal ostaje slobodan.</p>
<p>Prvi build traje oko minut, dok Composer sve preuzme. Sledeći ponovo koriste već instalirane pakete sve dok se {c("composer.lock")} ne promeni, pa traju nekoliko sekundi. Otvorite <a href="http://localhost:8000/swagger/">localhost:8000/swagger/</a> i trebalo bi da vidite dokumentaciju API-ja.</p>
{h2("5-changing-code", "5. Kada menjate kod")}
<p>Ovo je jedina stvar koja ljude iznenadi. PHP kontejner ne čita vaš folder projekta, već pokreće kopiju napravljenu prilikom builda. Zato:</p>
<div class="tbl"><table>
<thead><tr><th>Promenili ste</th><th>Šta da uradite</th></tr></thead>
<tbody>
<tr><td>PHP fajl u {c("src/")} ili {c("app/")}, šablon, {c("composer.json")}</td><td>{c("docker compose up -d --build")}, par sekundi</td></tr>
<tr><td>Fajl u {c("public/")}: admin panel, Swagger UI</td><td>Osvežite pregledač. nginx ovaj folder čita direktno sa vašeg diska</td></tr>
<tr><td>{c(".env")} ili {c("firebase.json")}</td><td>{c("docker compose up -d")}. Ova dva fajla se dele sa kontejnerom i nikad se ne kopiraju, da vam tajne ne bi završile u image-u</td></tr>
</tbody></table></div>
{note(f"Zašto jednostavno ne podelimo ceo folder sa kontejnerom, pa da se svaka izmena odmah vidi? Tako je i bilo na početku, i na Windowsu je običan zahtev trajao i do 350 ms umesto oko 15 ms. Kako smo otkrili zašto, pročitajte na sledećoj stranici, <a href='docker-performance.html'>Zašto je Docker bio spor</a>.", "tip")}
{h2("6-tools", "6. Kako zaviriti unutra")}
<p>phpMyAdmin kreće zajedno sa stekom, na <a href="http://localhost:8080">localhost:8080</a>. Prijavite se sa svojim {c("DB_USER")} i {c("DB_PASSWORD")}. Možete i da povežete klijent baze, na primer DBeaver ili HeidiSQL, na {c("127.0.0.1:3306")} sa istim korisnikom.</p>
<p>Nekoliko komandi koje dobro dođu:</p>
{code("bash", """docker compose ps                  # koji kontejneri rade
docker compose logs -f php         # prati izlaz PHP-a (Ctrl+C za kraj)
docker compose exec php bash       # otvori shell u PHP kontejneru
docker compose down                # zaustavi i ukloni kontejnere (podaci ostaju)""")}
{note(f"Baza i phpMyAdmin slušaju samo na {c('127.0.0.1')}, pa ostali računari na vašem Wi-Fi-ju ne mogu do njih. Inače bi ih Docker otvorio celoj mreži, mimo firewalla. Više o tome u poglavlju <a href='security.html#ports'>Bezbednost</a>.")}
{h2("possible-problems", "Mogući problemi")}
<p><b>Port 3306 je zauzet.</b> Na računaru vam već radi neki drugi MySQL. Podesite {c("DB_HOST_PORT=3307")} u {c(".env")} i pokrenite ponovo. Zauzet je port 8080? Podesite {c("PMA_HOST_PORT")}.</p>
<p><b>Izmena u PHP-u ništa ne menja.</b> Kontejner i dalje pokreće staru kopiju. Pokrenite {c("docker compose up -d --build")}.</p>
<p><b>Podešavanja se ignorišu.</b> PHP-FPM ne prosleđuje PHP-u promenljive okruženja kontejnera, pa svako podešavanje mora da bude u {c(".env")}.</p>
<p><b>Docker je pokrenuo produkcijski stek.</b> U {c(".env")} nedostaje red {c("COMPOSE_FILE")}. Dodajte ga ili pokrenite {c("docker compose -f compose.dev.yaml up -d --build")}.</p>
''')

page("docker-performance.html", f'''
<p>Kada smo projekat prvi put prebacili u Docker, radio je, ali je bio trom: svaki klik u Swagger UI-ju potrajao bi primetan trenutak. Ova stranica prati, korak po korak, kako smo našli uzrok. U istu zamku upadaju mnogi PHP projekti na Windowsu i macOS-u, pa vredi znati za nju.</p>
{h2("the-symptom", "Simptom")}
<p>Na Docker Desktopu za Windows, sa folderom projekta podeljenim sa kontejnerima:</p>
<div class="tbl"><table>
<thead><tr><th>Zahtev</th><th>Vreme</th></tr></thead>
<tbody>
<tr><td>{c("GET /")}: samo preusmerenje, skoro bez ikakvog posla</td><td>oko 850 ms</td></tr>
<tr><td>{c("GET /openapi.json")}: skenira kod</td><td>oko 1,7 s, a 2,5 s kada ponovo pravi specifikaciju</td></tr>
</tbody></table></div>
<p>Preusmerenje bi trebalo da traje nekoliko milisekundi. Kada je i prazan zahtev spor, vreme ne odlazi na vaš kod, već na nešto oko njega.</p>
{h2("bind-mounts", "Prvi trag: svako čitanje fajla prelazi granicu")}
<p>Docker kontejnerima treba Linux. Na Windowsu i macOS-u Docker Desktop ih pokreće u maloj Linux virtuelnoj mašini. Kada kontejner čita fajl iz vašeg foldera projekta (to se zove <i>bind mount</i>), čitanje mora da izađe iz virtuelne mašine do Windowsa i da se vrati:</p>
{pipe([("php","PHP u kontejneru","treba mu fajl"),("server","Linux VM","pita domaćina"),("folder","Windows","čita vaš disk"),("server","Linux VM","vraća odgovor"),("php","PHP","nastavlja")])}
<p>Svaki takav put je kratak, oko 2 ms samo da se proveri da li fajl postoji i kada je menjan, a samo čitanje traje još duže. Jedan put nije problem. Ali PHP za svaki zahtev učitava gomilu fajlova: Slim, PHP-DI, JWT biblioteka i ostatak foldera {c("vendor/")} zajedno čine oko 200 fajlova. 200 fajlova puta par milisekundi daje skoro celu sekundu.</p>
{note("Na Linuxu između nema virtuelne mašine, pa je bind mount brz kao i običan folder. Zato se ovaj problem na Linux serveru nikad ne pojavi.", "tip")}
{h2("vendor", "Prva popravka: vendor/ ostaje u Dockeru")}
<p>{c("vendor/")} se ne menja dok radite, pa smo ga prebacili u Docker <i>volumen</i>, skladište koje živi unutar virtuelne mašine. Zahtevi su pali na oko 65 ms, a ponovno pravljenje specifikacije na 0,6 s. Mnogo bolje, ali i dalje sporo za zahtev koji ništa ne radi.</p>
{h2("opcache", "Drugi trag: OPcache stalno proverava")}
<p>PHP ne čita izvorni kod pri svakom zahtevu. <b>OPcache</b> drži prevedeni kod u memoriji, pa „zagrejan“ zahtev ne košta skoro ništa. Ali OPcache podrazumevano na svakih par sekundi proverava da li se fajl na disku promenio ({c("opcache.revalidate_freq=2")}), da bi se vaše izmene videle. I PHP-ov <i>realpath cache</i>, koji pamti gde se fajlovi nalaze, posle nekog vremena ističe.</p>
<p>To je objasnilo jednu čudnu pojavu: dva brza zahteva zaredom bila su brza, ali prvi zahtev posle nekoliko sekundi mirovanja trajao je od 90 do 350 ms. Keševi su istekli i PHP je ponovo proveravao svaki fajl, opet kroz spori deljeni folder.</p>
{h2("the-fix", "Rešenje: kod se ugrađuje u image")}
<p>Rešenje je bilo da PHP kontejneru uopšte ne delimo kod. {c("Dockerfile")} kopira projekat u image, a kontejner pokreće tu kopiju:</p>
{code("bash", """# prvo paketi: ovaj korak se ponovo koristi dok se composer.lock ne promeni
COPY composer.json composer.lock ./
RUN composer install --no-autoloader --prefer-dist --no-interaction --no-progress

# zatim sama aplikacija
COPY . .
RUN composer dump-autoload --optimize""", "Dockerfile (skraćeno)")}
<p>Fajlovi sada žive unutar virtuelne mašine, pa se brzo čitaju. A pošto ne mogu da se promene dok kontejner radi, OPcache ne mora ni da ih proverava. To mu kaže {c("docker/php/app.ini")}:</p>
{code("ini", """; The code is built into the image and never changes while the container runs, so OPcache never
; needs to look at the files again. A new image (docker compose up -d --build) starts with an empty cache
opcache.validate_timestamps = 0""", "docker/php/app.ini")}
<p>Zahtevi sada traju od 12 do 20 ms, bez obzira na to da li je sistem mirovao.</p>
{h2("the-price", "Cena")}
<p>Ništa nije besplatno. Pošto kontejner pokreće kopiju, izmena u PHP-u se vidi tek posle novog builda:</p>
{code("bash", "docker compose up -d --build")}
<p>Zahvaljujući redosledu slojeva u {c("Dockerfile")}-u, build bez novih paketa traje nekoliko sekundi. Fajlovi u {c("public/")} se u steku za razvoj i dalje dele, jer ih nginx samo šalje pregledaču i ne učitava ih na stotine po zahtevu.</p>
{h2("measure", "Izmerite sami")}
<p>Uvek prvo merite, pa tek onda popravljajte. {c("curl")} može da ispiše koliko je zahtev trajao:</p>
{code("bash", """curl -o /dev/null -s -w "%{time_total}s\\n" http://127.0.0.1:8000/""")}
<p>Pokrenite ga nekoliko puta, sačekajte deset sekundi i pokrenite ponovo: kazna za mirovanje kao što je bila naša odmah se vidi. U pregledaču isti broj za svaki zahtev pokazuje kartica Network u alatima za programere.</p>
{note(f"Na Windowsu testirajte sa {c('127.0.0.1')}, a ne sa {c('localhost')}. Windows prvo pokušava IPv6 adresu {c('::1')} i čeka oko 200 ms pre nego što odustane, a produkcijski stek sluša samo na IPv4. To čekanje nema veze sa vašim API-jem, ali izgleda baš kao spor API.", "warn")}
{h2("lessons", "Šta poneti odavde")}
<ul>
<li>Kada je spor čak i prazan zahtev, tražite uzrok oko koda, a ne u njemu.</li>
<li>Mnogo malih troškova pomnoženo mnogo puta se sabere. Pitajte se koliko često se nešto dešava, a ne samo koliko traje jednom.</li>
<li>Keševi mogu da sakriju problem dok ne isteknu. Testirajte i „zagrejan“ zahtev i zahtev posle pauze.</li>
<li>Zapišite brojeve pre i posle izmene. Samo tako znate da je popravka uspela.</li>
</ul>
''')

page("local-setup.html", f'''
<p>Ako vam je draža sopstvena PHP instalacija, na primer XAMPP, potrebni su vam PHP 8.2 sa ekstenzijama {c("gd")} i {c("pdo_mysql")}, <a href="https://getcomposer.org/">Composer</a> i MySQL ili MariaDB server.</p>
{h2("built-in-server", "Ugrađeni PHP server")}
<p>Najbrži način. Instalirajte zavisnosti, pa pokrenite server iz foldera {c("public/")}, jer {c("index.php")} učitava fajlove sa putanjama u odnosu na njega:</p>
{code("bash", "composer install\ncd public\nphp -S localhost:8000")}
{h2("apache", "Apache")}
<img class="inline-logo" src="img/apache.png" alt="Apache HTTP Server">
<p>Na Apacheu dva {c(".htaccess")} fajla šalju svaki zahtev na {c("public/index.php")}. Onaj u korenu projekta sve prosleđuje u {c("public/")}:</p>
{code("apache", src(".htaccess"), ".htaccess")}
<p>a {c("public/.htaccess")} Slimu predaje svaku putanju koja nije stvarni fajl ili folder:</p>
{code("apache", src("public/.htaccess"), "public/.htaccess")}
{note(f"Poslednji red u oba fajla prosleđuje PHP-u zaglavlje {c('Authorization')}. Bez njega JWT nikad ne stigne do aplikacije i svaka zaštićena ruta vraća 401.")}
{h2("virtual-host", "Sopstveni domen")}
<p>Umesto da otvarate {c("localhost/inventory-system-backend")}, projektu možete dati sopstvenu adresu. U Apacheovom {c("httpd.conf")} skinite komentar sa reda {c("Include conf/extra/httpd-vhosts.conf")}, pa dodajte sajt u {c("httpd-vhosts.conf")}:</p>
{code("apache", '''<VirtualHost *:80>
    DocumentRoot "C:/xampp/htdocs/inventory-system-backend"
    ServerName inventory.localhost
    <Directory "C:/xampp/htdocs/inventory-system-backend">
        Require all granted
        AllowOverride All
    </Directory>
</VirtualHost>''', "httpd-vhosts.conf")}
<p>Restartujte Apache i otvorite {c("inventory.localhost")}. Imena koja se završavaju na {c(".localhost")} rade bez ikakvih dodatnih izmena; za bilo koje drugo ime dodajte i red kao što je {c("127.0.0.1 inventory.test")} u hosts fajl.</p>
''')

page("environment-variables.html", f'''
<p>Lozinkama, ključevima i adresama nije mesto u kodu. Čuvamo ih u fajlu {c(".env")}, koji <a href="https://github.com/vlucas/phpdotenv">phpdotenv</a> učitava pri pokretanju aplikacije.</p>
{h2("env-files", "Fajlovi .env i .env.example")}
<p>{c(".env.example")} je u Gitu i navodi svako podešavanje sa primer-vrednošću. Svaki programer ga kopira u {c(".env")} i upisuje svoje vrednosti. {c(".env")} je naveden u {c(".gitignore")}, tako da prave tajne nikad ne završe u repozitorijumu.</p>
{code("bash", "cp .env.example .env")}
{h2("loading", "Učitavanje promenljivih")}
<p>{c("public/index.php")} učitava fajl jednom, pre svega ostalog:</p>
{code("php", '''use Dotenv\\Dotenv as dotSetup;

$dEnv = dotSetup::createImmutable(__DIR__ . '/../');
$dEnv->safeLoad();''')}
<p>Posle toga je svaka vrednost dostupna kroz {c("$_ENV")}, na primer {c("$_ENV['JWT_SECRET']")}. {c("safeLoad()")} ne puca kada fajl ne postoji, što je zgodno na serverima koji promenljive podešavaju na drugi način.</p>
{h2("variables", "Čemu služi koja promenljiva")}
<div class="tbl"><table>
<thead><tr><th>Promenljive</th><th>Služe za</th></tr></thead>
<tbody>
<tr><td>{c("DB_DRIVER")} {c("DB_HOST")} {c("DB_USER")} {c("DB_PASSWORD")} {c("DB_NAME")} {c("DB_CHARSET")}</td><td>Vezu sa bazom, koju otvara {c("DatabaseController")}</td></tr>
<tr><td>{c("EMAIL_HOST")} {c("EMAIL_PORT")} {c("EMAIL_SMTP_SECURE")} {c("EMAIL_USERNAME")} {c("EMAIL_PASSWORD")} {c("EMAIL_FROM")} {c("EMAIL_FROM_USR")}</td><td>Slanje mejlova za aktivaciju naloga, promenu lozinke i zadatke, preko PHPMailera</td></tr>
<tr><td>{c("JWT_SECRET")}</td><td>Potpisivanje i proveru tokena za prijavu</td></tr>
<tr><td>{c("MAIN_URL_BE")} {c("MAIN_URL_FE")}</td><td>Adrese backenda i frontenda, za CORS i kao adresa servera u Swaggeru</td></tr>
<tr><td>{c("IS_DEV")}</td><td>Kada je uključena, greške vraćaju celu poruku izuzetka, fajl i red</td></tr>
<tr><td>{c("BUCKET_URL")} {c("PROJECT_ID")} {c("LOCAL_STORAGE_URL")}</td><td>Firebase Storage i lokalni folder za otpremljene fajlove</td></tr>
</tbody></table></div>
{note(f"Nikad ne komitujte {c('.env')} ni {c('firebase.json')}. Ako tajna ipak završi na GitHubu, promenite je, jer ostaje u istoriji Gita.", "warn")}
''', ("img/dotenv.png", "phpdotenv, autori Vance Lucas i Graham Campbell"))

page("architecture.html", f'''
<p>Ovo poglavlje prikazuje sistem kao celinu: gde se koristi, na kojim mašinama radi i kako one međusobno komuniciraju. Kako je organizovan PHP kod unutar API-ja, opisano je u poglavlju <a href="layers.html">Kontroleri, servisi i repozitorijumi</a>.</p>
<p>Isti kod može da se hostuje na različite načine. Ovde su nacrtana dva, da biste mogli da ih uporedite: server na kome radi Docker i server na kome su programi instalirani direktno, a njima se upravlja kroz Virtualmin.</p>
{chapter([("architecture-docker.html","docker","API u Docker kontejnerima iza Caddyja, i isti stek na vašem računaru."),("architecture-virtualmin.html","cog","Jedan Linux server sa direktno instaliranim Apacheom, PHP-om i MariaDB-om, kojim se upravlja kroz Virtualmin.")])}
{h2("reading-the-diagrams", "Kako čitati dijagrame")}
<p>Dijagrami su UML <i>dijagrami raspoređivanja</i> (deployment diagrams). Koriste ove oblike:</p>
<div class="tbl"><table><tbody>
<tr><td><b>Čvor</b></td><td>3D kutija je mašina: telefon, računar, server ili servis koji vodi neko drugi, označen sa {c("«external»")}.</td></tr>
<tr><td><b>Izvršno okruženje</b></td><td>Zaobljena kutija unutar čvora u kojoj radi softver: pregledač, Docker kontejner, sistemski servis.</td></tr>
<tr><td><b>Artefakt</b></td><td>Kutija sa presavijenim uglom je skup fajlova postavljenih na to mesto, recimo React aplikacija.</td></tr>
<tr><td><b>Komunikaciona putanja</b></td><td>Linija između njih. Strelica kreće od strane koja otvara vezu. Mali kvadrat na ivici čvora je otvoren port.</td></tr>
</tbody></table></div>
<p>Svaki dijagram u donjem desnom uglu ima okruglo dugme koje ga otvara preko celog ekrana, što dobro dođe na telefonu.</p>
{h2("the-system", "Sistem")}
<p>Šta god da radi na serveru, sistem se sastoji od istih delova:</p>
<ul>
<li><b>Radnici i poslodavci</b> koriste aplikaciju InSystem, React frontend koji radi u njihovom pregledaču. Njeni fajlovi stižu sa statičkog hostinga, kao što je Vercel. Frontend ima <a href="https://github.com/cofi333/inventory-system-frontend">sopstveni repozitorijum</a>.</li>
<li><b>API server</b> pokreće ovaj projekat: Slim REST API i njegovu bazu. Aplikacija razgovara samo sa API-jem: šalje JSON preko HTTPS-a, sa JWT-om dobijenim pri prijavi u zaglavlju {c("Authorization")}.</li>
<li><b>Administratori</b> koriste <a href="dashboard.html">admin panel</a>, stranicu koja se isporučuje iz {c("public/")} na API serveru, pored Swagger UI-ja.</li>
<li><b>Dva spoljna servisa</b> pomažu API-ju: <b>SMTP server</b> isporučuje njegove mejlove (aktivacija, nova lozinka, novi zadaci), a <b>Firebase Storage</b> čuva otpremljene slike i QR kodove.</li>
<li><b>Dnevni tajmer</b> (cron) na serveru poziva {c("POST /api/tasks/reminders")}, a API šalje mejlove sa podsetnicima za zadatke kojima ističe rok.</li>
</ul>
<p>Dve stranice se razlikuju samo po tome šta se dešava unutar API servera.</p>
{h2("where-data-lives", "Gde se čuvaju podaci")}
<ul>
<li><b>Zapisi</b> (firme, prostorije, predmeti, timovi, zadaci, skeniranja) su u MariaDB-u, pa je baza jedino što morate da bekapujete. Uz Docker su njeni fajlovi u volumenu {c("mariadb-data")}. Uz Virtualmin su u folderu sa podacima samog servera baze, a Virtualminove rezervne kopije mogu da ga obuhvate.</li>
<li><b>Fajlovi</b> (slike predmeta, QR kodovi, profilne slike) su u Firebase Storageu. API ih upisuje u {c("public/tmp/")} samo usput, na putu do tamo.</li>
<li><b>Prijava</b> se uopšte ne čuva na serveru. Nosi je JWT, a čuva pregledač.</li>
<li><b>Podešavanja i ključevi</b> dolaze iz {c(".env")} i {c("firebase.json")} pored koda.</li>
</ul>
''')

page("architecture-docker.html", f'''
<p>Ovde je API server Linux VPS sa Dockerom. nginx, PHP i MariaDB rade u kontejnerima, istim onim koje pokrećete kod kuće, a Caddy ispred njih brine o HTTPS-u. Ako su vam oblici na dijagramu novi, prvo pročitajte <a href="architecture.html#reading-the-diagrams">Kako čitati dijagrame</a>.</p>
{h2("the-system", "Sistem")}
{system_diagram()}
<p>Pratimo radnika koji skenira predmet:</p>
<ol class="steps">
<li>Otvara aplikaciju InSystem. Pregledač preuzima React aplikaciju sa <b>hostinga frontenda</b>, koji samo isporučuje statičke fajlove.</li>
<li>Od tog trenutka aplikacija razgovara samo sa <b>API serverom</b>: šalje JSON preko HTTPS-a, sa JWT-om iz prijave u zaglavlju {c("Authorization")}.</li>
<li>Na serveru <b>Caddy</b> rešava HTTPS i prosleđuje zahtev <b>nginx</b>-u, nginx ga predaje <b>PHP-FPM</b>-u, gde radi Slim aplikacija, a ona čita i upisuje u <b>MariaDB</b>.</li>
<li>Kada je potrebno, API šalje mejlove preko <b>SMTP servera</b>, a slike i QR kodove čuva u <b>Firebase Storageu</b>.</li>
</ol>
<p>Administratori rade u <a href="dashboard.html">admin panelu</a>. To nije zasebna aplikacija: nginx ga isporučuje iz {c("public/")} na API serveru, pored Swagger UI-ja. Jednom dnevno <b>cron</b> na serveru poziva {c("POST /api/tasks/reminders")}, a API šalje podsetnike za zadatke kojima ističe rok.</p>
{h2("parts", "Čime se koji deo bavi")}
<div class="tbl"><table>
<thead><tr><th>Deo</th><th>Posao</th></tr></thead>
<tbody>
<tr><td>Aplikacija InSystem</td><td>React frontend koji koriste radnici i poslodavci. Radi u njihovom pregledaču</td></tr>
<tr><td>Hosting frontenda</td><td>Isporučuje build React aplikacije. Odgovara bilo koji statički hosting</td></tr>
<tr><td>Caddy</td><td>Jedini program okrenut internetu: pribavlja HTTPS sertifikat od Let's Encrypta i prosleđuje zahteve nginx-u</td></tr>
<tr><td>nginx</td><td>Isporučuje fajlove iz {c("public/")} (admin panel, Swagger UI), a sve ostale zahteve prosleđuje PHP-u. Na serveru je {c("public/")} ugrađen u njegov image. Sluša na {c("127.0.0.1:8000")}, pa do njega može samo Caddy</td></tr>
<tr><td>PHP-FPM</td><td>Izvršava {c("public/index.php")}, odnosno Slim aplikaciju: proverava JWT, primenjuje pravila, razgovara sa bazom. Njegov image sadrži ceo projekat; iz foldera na serveru stižu samo {c(".env")} i {c("firebase.json")}</td></tr>
<tr><td>MariaDB</td><td>Baza podataka. Njeni fajlovi su u volumenu {c("mariadb-data")}, pa preživljavaju restartovanje. Nijedan port nije otvoren ka internetu</td></tr>
<tr><td>cron</td><td>Pokreće dnevne podsetnike za zadatke</td></tr>
<tr><td>SMTP server</td><td>Isporučuje mejlove koje API šalje preko PHPMailera (podešavanja {c("EMAIL_*")})</td></tr>
<tr><td>Firebase Storage</td><td>Čuva otpremljene slike i QR kodove ({c("BUCKET_URL")})</td></tr>
</tbody></table></div>
<p>Primetite da se na serveru između foldera projekta i kontejnera ne deli ništa osim dva fajla sa tajnama. Server pokreće tačno one image-e koji su napravljeni, a nova verzija znači novi build. Kako se server podešava, opisano je u poglavlju <a href="deploy-docker.html">Docker na VPS-u</a>, a zašto je samo Caddy okrenut internetu, u poglavlju <a href="security.html#ports">Bezbednost</a>.</p>
{h2("on-your-computer", "Na vašem računaru")}
{dev_diagram()}
<p>Tokom razvoja sve radi na jednoj mašini, sa istim kontejnerima. Razlike su sledeće:</p>
<ul>
<li>Nema Caddyja ni HTTPS-a: API odgovara na <a href="http://localhost:8000">localhost:8000</a>, a React aplikacija radi sa sopstvenog dev servera.</li>
<li>Koristi se drugi Compose fajl, {c("compose.dev.yaml")}, koji bira red {c("COMPOSE_FILE")} u vašem {c(".env")}.</li>
<li>nginx čita {c("public/")} direktno iz foldera projekta (isprekidane linije), pa je za izmene u panelu dovoljno osvežavanje. PHP pokreće kopiju ugrađenu u svoj image, pa izmena u PHP-u traži {c("docker compose up -d --build")}. Zašto se taj deo ne deli, objašnjava stranica <a href="docker-performance.html">Zašto je Docker bio spor</a>.</li>
<li>MariaDB je objavljena na portu 3306 (ili {c("DB_HOST_PORT")}), da biste mogli da se povežete klijentom baze. Kao i phpMyAdmin, sluša samo na {c("127.0.0.1")}, pa ostali računari na mreži ne mogu do nje.</li>
</ul>
{note(f"Lokalni stek pokreće i phpMyAdmin na <a href='http://localhost:8080'>localhost:8080</a>, da biste mogli da gledate bazu dok radite. To je alat, a ne deo sistema, pa ga dijagrami izostavljaju.", "tip")}
''', wide=True)

page("architecture-virtualmin.html", f'''
<p>Ne radi svaki server sa Dockerom. Mnoge hosting firme i škole daju vam običan Linux server sa <a href="https://www.virtualmin.com/">Virtualminom</a>, veb kontrolnim panelom napravljenim na Webminu. Apache, PHP i MariaDB su tada instalirani direktno na operativni sistem (kaže se <i>bare metal</i>, čak i kada je server VPS), a njima upravljate iz pregledača umesto iz komandne linije.</p>
<p>Spolja sistem izgleda isto kao na <a href="architecture-docker.html">stranici o Dockeru</a>. Menja se samo unutrašnjost API servera.</p>
{h2("the-system", "Sistem")}
{virtualmin_diagram()}
<p>Pratimo istog radnika koji skenira predmet:</p>
<ol class="steps">
<li>Otvara aplikaciju InSystem. Pregledač preuzima React aplikaciju sa <b>Vercela</b>, gde je hostovan build frontenda.</li>
<li>Aplikacija šalje zahteve preko HTTPS-a na <b>server</b>, sa JWT-om u zaglavlju {c("Authorization")}.</li>
<li>Prima ih <b>Apache</b>. On sam rešava HTTPS, sa sertifikatom koji je Virtualmin dobio od Let's Encrypta, i pronalazi sajt po imenu domena. {c(".htaccess")} fajlovi šalju zahtev na {c("public/index.php")}.</li>
<li>Apache predaje zahtev <b>PHP-FPM</b>-u, gde radi Slim aplikacija. Ona čita i upisuje u <b>MariaDB</b>, koja radi na istoj mašini i do nje se ne može spolja.</li>
<li>Kao i ranije, mejlovi idu preko <b>SMTP servera</b>, a fajlovi u <b>Firebase Storage</b>.</li>
</ol>
<p>Administratori otvaraju admin panel iz {c("public/")}, koji ovaj put isporučuje Apache. <b>cron</b> jednom dnevno poziva {c("POST /api/tasks/reminders")}. Kod stiže na server tako što ga sa <b>svog računara</b> otpremite FileZillom preko SFTP-a.</p>
{h2("parts", "Čime se koji deo bavi")}
<div class="tbl"><table>
<thead><tr><th>Deo</th><th>Posao</th></tr></thead>
<tbody>
<tr><td>Vercel</td><td>Hostuje build React aplikacije, odnosno frontend InSystema</td></tr>
<tr><td>Virtualmin</td><td>Kontrolni panel, na {c("https://vas-server:10000")}. Pravi <i>virtuelne servere</i> (po jedan za svaki domen, svaki sa sopstvenim Linux korisnikom, home folderom, sajtom i bazom) i za njih podešava Apache, PHP, MariaDB i sertifikate</td></tr>
<tr><td>Apache</td><td>Veb server okrenut internetu na portu 443. Isporučuje fajlove iz {c("public/")} (admin panel, Swagger UI), a sve ostale zahteve prosleđuje PHP-u</td></tr>
<tr><td>PHP-FPM</td><td>Izvršava {c("public/index.php")}, odnosno Slim aplikaciju. Virtualmin svakom virtuelnom serveru daje zaseban PHP-FPM pool, pa jedan sajt ne može da čita fajlove drugog</td></tr>
<tr><td>MariaDB</td><td>Baza podataka, instalirana kao sistemski servis. Virtualmin pravi bazu i njenog korisnika. Nijedan port nije otvoren ka internetu</td></tr>
<tr><td>Kod u public_html</td><td>Fajlovi projekta, otpremljeni u folder {c("public_html")} virtuelnog servera</td></tr>
<tr><td>cron</td><td>Pokreće dnevne podsetnike za zadatke</td></tr>
<tr><td>SMTP server</td><td>Spoljni mejl servis koji isporučuje mejlove koje API šalje (podešavanja {c("EMAIL_*")}). Virtualmin može da pokreće i sopstveni mejl server, ali ga API ne koristi</td></tr>
<tr><td>Firebase Storage</td><td>Čuva otpremljene slike i QR kodove ({c("BUCKET_URL")})</td></tr>
<tr><td>Vaš računar</td><td>Tu pravite build projekta i odatle ga FileZillom otpremate</td></tr>
</tbody></table></div>
{h2("setting-it-up", "Podešavanje")}
<p>Virtualmin podržava, između ostalog, Ubuntu 24.04 LTS, Debian 12 i Rocky Linux ili AlmaLinux od 8 do 10 (pogledajte stranicu <a href="https://www.virtualmin.com/docs/os-support/">OS support</a>). Kada je instaliran, koraci su sledeći:</p>
<ol class="steps">
<li><b>Napravite virtuelni server</b> za domen API-ja, na primer {c("api.example.com")}. Virtualmin pravi Linux korisnika, home folder kao što je {c("/home/example")} sa folderom {c("public_html")} unutra, Apache sajt i, ako to čekirate, bazu.</li>
<li><b>Izaberite PHP 8.2</b> za sajt, pod <i>Web Configuration › PHP Options</i>. PHP-FPM je Virtualminov podrazumevani način pokretanja PHP-a. Aplikaciji su potrebne ekstenzije {c("gd")} i {c("pdo_mysql")}.</li>
<li><b>Pribavite sertifikat</b>: <i>Manage Virtual Server › Setup SSL Certificate › SSL Providers</i>, izaberite Let's Encrypt, kliknite <i>Request Certificate</i> i uključite automatsko obnavljanje. Sertifikati važe 90 dana, pa je obnavljanje bitno.</li>
<li><b>Napravite build i otpremite kod.</b> Pokrenite {c("bin/build.sh")} kako je opisano u poglavlju <a href="deploy-build-script.html">Pomoću build skripte</a>, pa se FileZillom povežite preko SFTP-a (port 22, korisnik i lozinka virtuelnog servera) i otpremite sadržaj foldera {c("build/")} u {c("public_html")}.</li>
<li><b>Uvezite bazu</b>: otpremite SQL dump i uvezite ga u bazu koju je napravio Virtualmin.</li>
<li><b>Dodajte posao za podsetnike</b> pod <i>Webmin › System › Scheduled Cron Jobs</i>: jednom dnevno, kao korisnik virtuelnog servera, komanda kao što je {c("curl -s -X POST https://api.example.com/api/tasks/reminders")}.</li>
</ol>
<p>Otpremljenom {c(".env")}-u trebaju produkcijske vrednosti: ime baze, korisnik i lozinka iz Virtualmina, {c("MAIN_URL_BE")} i {c("MAIN_URL_FE")} (adresa na Vercelu, koristi se za CORS), {c("IS_DEV=false")} i {c("LOCAL_STORAGE_URL")} koji pokazuje na stvarni folder {c("public/")}, na primer {c("/home/example/public_html/public/")}. {c("firebase.json")} ide pored njega.</p>
{note(f"Sajt radi samo ako Apache čita oba {c('.htaccess')} fajla (<a href='local-setup.html#apache'>prikazani su ovde</a>): onaj u korenu sve prosleđuje u {c('public/')}, pa ostatak koda ostaje nedostupan, a oba prosleđuju PHP-u zaglavlje {c('Authorization')}. Ako svaka ruta vraća 404, ili svaka zaštićena ruta vraća 401, prvo to proverite.", "warn")}
{h2("compared-with-docker", "U poređenju sa Dockerom")}
<div class="tbl"><table>
<thead><tr><th></th><th>Uz Docker</th><th>Uz Virtualmin</th></tr></thead>
<tbody>
<tr><td>Veb server i HTTPS</td><td>Caddy spreda, nginx unutar steka</td><td>Apache radi oboje</td></tr>
<tr><td>Kako PHP, MariaDB i veb server dospeju na server</td><td>Kao kontejneri, opisani u {c("compose.yaml")}, napravljeni iz {c("Dockerfile")}-a</td><td>Instalirani na sistem, podešeni kroz Virtualmin</td></tr>
<tr><td>Kako kod dospe na server</td><td>Server ga povlači Gitom</td><td>Vi pravite build i otpremate ga FileZillom</td></tr>
<tr><td>Isto kao na vašem računaru?</td><td>Da, isti kontejneri</td><td>Slično, ali su verzije one koje server ima instalirane</td></tr>
<tr><td>Upravljanje</td><td>Komandna linija preko SSH-a</td><td>Uglavnom klikovi u veb panelu</td></tr>
<tr><td>Više sajtova na jednom serveru</td><td>Može, ali sve povezujete sami</td><td>Upravo za to je i napravljen: jedan virtuelni server po domenu</td></tr>
</tbody></table></div>
<p>Nijedan nije bolji u opštem smislu. Docker vam daje tačno ono što ste testirali kod kuće, a Virtualmin je prijatniji ako ne želite da učite Docker ili ako server već hostuje druge sajtove.</p>
''', wide=True)

page("basic-slim-setup.html", f'''
<img class="inline-logo" src="img/slim.png" alt="Slim, mikro frejmvork za PHP">
<p>Slim je mali frejmvork koji dve stvari radi dobro: usmerava HTTP zahteve do vašeg koda i oko njih pokreće middleware. Sve ostalo, recimo bazu ili mejlove, dodajemo sami.</p>
{h2("what-this-covers", "Šta ovde nalazite")}
{chapter([("slimphp-installation.html","slim","Instalacija Slima i prva ruta."),("project-structure.html","box","Gde stoji koja vrsta fajlova."),("decoupling.html","php","Middleware i rute izlaze iz index.php."),("layers.html","braces","Kontroleri, servisi, repozitorijumi i DI kontejner.")])}
''')

page("slimphp-installation.html", f'''
{h2("1-install", "1. Instalirajte zavisnosti")}
<p>Composerom instalirajte Slim i jednu PSR-7 implementaciju (objekte koji predstavljaju zahteve i odgovore):</p>
{code("bash", "composer require slim/slim:\"4.*\"\ncomposer require slim/psr7")}
{h2("2-htaccess", "2. Svaki zahtev ide na index.php")}
<p>Slim aplikacija ima jednu ulaznu tačku, {c("public/index.php")}. Na Apacheu se za to brinu dva mala {c(".htaccess")} fajla; prikazani su u poglavlju <a href="local-setup.html#apache">Pokretanje bez Dockera</a>. Uz Docker isti posao obavlja nginx.</p>
{h2("3-first-route", "3. Prvi redovi koda")}
<p>U {c("public/index.php")} učitajte Composerov autoloader, napravite aplikaciju, dodajte osnovni middleware i jednu rutu:</p>
{code("php", '''<?php
use Psr\\Http\\Message\\ResponseInterface as Response;
use Psr\\Http\\Message\\ServerRequestInterface as Request;
use Slim\\Factory\\AppFactory;
use Selective\\BasePath\\BasePathMiddleware;

require __DIR__ . '/../vendor/autoload.php';

$app = AppFactory::create();

$app->addBodyParsingMiddleware();
$app->add(new BasePathMiddleware($app));
$app->addRoutingMiddleware();
$app->addErrorMiddleware(true, false, false);

$app->get('/', function (Request $request, Response $response) {
    $response->getBody()->write('Hello World');
    return $response;
});

$app->run();''')}
<p>Otvorite sajt i videćete Hello World. To je cela, kompletna Slim aplikacija.</p>
{h2("4-why-split", "4. Zašto tu ne stajemo")}
<p>Ovo radi, ali pravi API ima više middleware-a i desetine ruta (ovaj projekat ih ima preko šezdeset). Kada je sve u jednom fajlu, brzo postane nepregledno. Na sledećim stranicama je opisano kako smo ga razbili na delove.</p>
''')

TREE_SR = '''root/
├── app/
│   ├── config/         routes.php, config.php, obrada grešaka
│   └── middleware/     base, cors, authorization, error; role, company, throttle (po ruti)
├── bin/                build.sh za postavljanje na server
├── docker/             nginx konfiguracija, PHP podešavanja, init folder za MariaDB
├── docs/               ova dokumentacija
├── public/             jedini folder vidljiv na vebu
│   ├── dash/           admin panel: prijava, panel i njihovi fajlovi
│   ├── swagger/        Swagger UI
│   ├── .htaccess
│   └── index.php
├── src/
│   ├── Controllers/
│   ├── Interfaces/
│   ├── Models/
│   ├── Providers/
│   ├── Repositories/
│   ├── Services/
│   └── Utilities/
├── templates/          šabloni za mejlove i PDF
├── tests/              PHPUnit testovi
├── vendor/             instalira ga Composer
├── .env.example
├── compose.yaml        Docker stek za produkciju
├── compose.dev.yaml    Docker stek za razvoj
├── Dockerfile
└── composer.json'''
page("project-structure.html", f'''
{code("text", TREE_SR, "Stablo projekta")}
{h2("breakdown", "Šta je gde")}
<div class="tbl"><table><tbody>
<tr><td>{c("app/")}</td><td>Postavka aplikacije: rute, podešavanja i middleware, svako u sopstvenom PHP fajlu</td></tr>
<tr><td>{c("bin/")}</td><td>Skripte za komandnu liniju, na primer build za postavljanje na server</td></tr>
<tr><td>{c("docker/")}</td><td>Konfiguracija Docker kontejnera: {c("nginx/default.conf")}, {c("php/app.ini")} i folder {c("mariadb/init/")} za SQL dumpove</td></tr>
<tr><td>{c("public/")}</td><td>Sve što pregledač sme direktno da učita. Veb server pokazuje ovde</td></tr>
<tr><td>{c("src/")}</td><td>Sve PHP klase, odnosno sam kod aplikacije</td></tr>
<tr><td>{c("templates/")}</td><td>HTML za mejlove i PDF izveštaj o zadatku</td></tr>
<tr><td>{c("tests/")}</td><td>Unit testovi</td></tr>
<tr><td>{c("vendor/")}</td><td>Paketi koje instalira Composer. Ne ide u Git</td></tr>
</tbody></table></div>
{note(f"Sa veba treba da bude dostupan samo {c('public/')}. Kada su {c('src/')}, {c('.env')} i ostalo van njega, niko ne može da preuzme vaš kod ili tajne.")}
{h2("autoloading", "Autoloading")}
<p>Svaki folder u {c("src/")} je jedan namespace. {c("composer.json")} ih mapira, pa Composer može da pronađe bilo koju klasu bez {c("require")}:</p>
{code("json", '''"autoload": {
    "psr-4": {
        "Controllers\\\\": "./src/Controllers",
        "Services\\\\": "./src/Services",
        "Repositories\\\\": "./src/Repositories",
        "Utilities\\\\": "./src/Utilities"
    }
}''', "composer.json")}
<p>Kada dodate novi folder, pokrenite {c("composer dump-autoload")}.</p>
''')

page("decoupling.html", f'''
<p>Hajde da jedan {c("index.php")} sa stranice o instalaciji razbijemo na male fajlove, od kojih svaki ima samo jedan posao.</p>
{h2("1-middleware", "1. Middleware u zasebnim fajlovima")}
<p>Napravite {c("app/middleware/")} i svakom middleware-u dajte fajl koji vraća funkciju. Ovo je {c("base.php")}:</p>
{code("php", src("app/middleware/base.php"), "app/middleware/base.php")}
<p>Projekat ima još tri: {c("cors.php")} dozvoljava zahteve samo sa adrese frontenda, {c("authorization.php")} proverava JWT, a {c("error.php")} pretvara greške u JSON odgovore.</p>
{h2("2-routes", "2. Rute u zasebnom fajlu")}
<p>Rute idu u {c("app/config/routes.php")}. Umesto funkcija, svaka ruta sada pokazuje na metodu klase kontrolera:</p>
{code("php", '''use Slim\\App as Slim;
use Controllers\\WebAPIController as API;

return function (Slim $app) {
    $app->get('/api/rooms/{room_id}/items', [API::class, 'getItemsByRoom']);
    $app->post('/api/auth/login', [API::class, 'loginUser']);
    // ...
};''', "app/config/routes.php")}
{h2("3-index", "3. Šta ostaje u index.php")}
<p>{c("index.php")} sada samo učitava delove i povezuje ih:</p>
{code("php", '''$app = AppFactory::create();

$base = require '../app/middleware/base.php';
$base($app);

$cors = require '../app/middleware/cors.php';
$cors($app);

$jwtAuth = require '../app/middleware/authorization.php';
$jwtAuth($app);

$errorHandler = require '../app/middleware/error.php';
$errorHandler($app);

$routes = require '../app/config/routes.php';
$routes($app);

$app->run();''', "public/index.php")}
{h2("4-order", "4. Redosled je bitan")}
<p>Slim pokreće middleware kao slojeve luka: onaj koji je dodat poslednji je spoljašnji i prvi vidi zahtev. Zato zahtev kroz njih prolazi obrnutim redom:</p>
{pipe([("browser","Zahtev",""),("shield","Obrada grešaka","hvata sve ispod sebe"),("jsonwebtokens","Provera JWT-a","odbija zahteve bez tokena"),("browser","CORS","proverava poreklo"),("slim","Rutiranje","bira kontroler")])}
<p>Više o tome pročitajte u Slimovom vodiču o <a href="https://www.slimframework.com/docs/v4/concepts/life-cycle.html">životnom ciklusu aplikacije</a> i o <a href="https://www.slimframework.com/docs/v4/concepts/middleware.html">middleware-u</a>.</p>
''')

page("layers.html", f'''
<p>Ruta bi mogla direktno da razgovara sa bazom, ali bi se onda validacija, SQL i formatiranje odgovora izmešali. Zato posao delimo na slojeve, a svaki domen (korisnici, firme, prostorije, predmeti, timovi, zadaci i ostali) prati isti obrazac.</p>
{pipe([("slim","Ruta","routes.php"),("braces","Kontroler","čita zahtev"),("cog","Servis","proverava, odlučuje"),("table","Repozitorijum","izvršava SQL"),("mariadb","Baza","MariaDB")])}
{h2("controller", "Kontroler")}
<p>{c("WebAPIController")} ima po jednu metodu za svaku rutu. Iz zahteva uzima ono što mu treba i prosleđuje dalje, ništa više:</p>
{code("php", '''public function getItemsByRoom(Request $request, Response $response, array $args): Response
{
    $room_id = (int)$args['room_id'];
    $resp = $this->itemServices->getItemsByRoom($room_id);
    $response->getBody()->write(json_encode($resp));
    return $response->withHeader('Content-type', 'application/json');
}''', "src/Controllers/WebAPIController.php")}
{h2("service", "Servis")}
<p>U servisima su pravila: proveravaju ulazne podatke pomoću {c("ValidatorUtility")}, po potrebi kombinuju više repozitorijuma i prave niz za odgovor sa poljima {c("status")}, {c("message")} i {c("description")}.</p>
{h2("repository", "Repozitorijum")}
<p>Repozitorijumi sadrže samo SQL, po jednu metodu za svaki upit, uz PDO prepared statements:</p>
{code("php", '''public function getItemsByRoom(int $room_id): ?array
{
    $dbConn = $this->dbController->openConnection();
    $sql = "SELECT item_id, item_name, serial_no FROM items WHERE room_id = :room_id";
    $stmt = $dbConn->prepare($sql);
    $stmt->bindParam(':room_id', $room_id, PDO::PARAM_INT);
    $stmt->execute();
    return $stmt->fetchAll(PDO::FETCH_ASSOC);
}''', "src/Repositories/ItemsRepository.php")}
{note(f"Repozitorijum za zadatke se piše {c('TaksRepository')}. Koristite to ime umesto da pravite drugi.", "tip")}
{h2("di-container", "Dependency injection")}
<p>Niko ne piše ručno {c("new ItemsServices(new ItemsRepository(...))")}. PHP-DI kontejner čita tipove u konstruktorima i sam pravi objekte. Samo klase kojima treba posebna postavka, kao Firebase, dobijaju provider u {c("src/Providers/")}.</p>
{h2("authorization", "Kome treba token")}
<p>Za svaku rutu pod {c("/api")} potreban je JWT, poslat kao {c("Authorization: Bearer <token>")}. Dobija se od {c("POST /api/auth/login")}, a za administratore od {c("POST /api/auth/admin/login")}. Izuzeci su navedeni u {c("app/config/config.php")}:</p>
{code("php", '''$ignorePath = [
    "/api/auth",
    "/api/tasks/reminders"
];''', "app/config/config.php")}
<p>Ispravan token nije dovoljan za svaku rutu. Token nosi i {c("role")}: {c("admin")}, {c("employer")} ili {c("worker")}. Rute koje smeju da koriste samo neke uloge u {c("routes.php")} dobijaju proveru uloge iz {c("app/middleware/role.php")}, koja svima ostalima odgovara sa 403. Administratori smeju da pozovu sve.</p>
{code("php", '''$role = require __DIR__ . '/../middleware/role.php';
$admin = $role('admin');
$employer = $role('admin', 'employer');

$app->get('/api/logs', [API::class, 'getAllLogs'])->add($admin);
$app->post('/api/rooms', [API::class, 'addRoom'])->add($employer);''', "app/config/routes.php")}
<p>Ni sama uloga nije dovoljna: poslodavac iz jedne firme ne sme da dira prostorije druge firme samo zato što je promenio id u URL-u. Provera firme u {c("app/middleware/company.php")} za svaki id u zahtevu (u putanji, query stringu i telu) traži kojoj firmi pripada i odgovara sa 403 ako to nije firma pozivaoca. Administratori ovu proveru preskaču.</p>
{code("php", '''$companyAccess = require __DIR__ . '/../middleware/company.php';
$company = $companyAccess($app->getContainer()->get(AccessRepository::class));

$app->delete('/api/rooms/{room_id}', [API::class, 'deleteRoom'])->add($company)->add($employer);''', "app/config/routes.php")}
<p>Dve rute za prijavu imaju i {c("app/middleware/throttle.php")}, koji usporava pogađanje lozinke. Posle 5 pogrešnih lozinki za jedan mejl sa jedne IP adrese, ili 20 neuspešnih prijava sa jedne IP adrese, u roku od 15 minuta, API odgovara sa {c("429 Too Many Requests")} i zaglavljem {c("Retry-After")}. Brojanje po IP adresi je namerno: da se zaključava samo nalog, svako bi mogao da zaključa pravog korisnika samo tako što bi kucao pogrešne lozinke u njegovo ime.</p>
{note("Sakrivanje stranice u frontendu ništa ne štiti: svako može da pošalje zahtev direktno API-ju. Provera mora da se desi na serveru, a uloga mora da dođe iz tokena, nikad iz parametra u zahtevu. Poglavlje <a href='security.html'>Bezbednost</a> prolazi kroz svaku proveru uz primere.", "warn")}
{h2("new-endpoint", "Dodavanje endpointa")}
<ol class="steps">
<li>Dodajte rutu u {c("routes.php")}. Putanje su malim slovima, u kebab-case obliku i u množini, sa id-jevima u putanji, kao {c("/api/rooms/{room_id}/items")}.</li>
<li>Dodajte metodu u {c("WebAPIController")}, sa njenom Swagger anotacijom (pogledajte <a href="swagger-php.html">SwaggerPHP korak po korak</a>).</li>
<li>Logiku stavite u servis, a upit u repozitorijum.</li>
<li>Ako ruta sme da pozove samo neke uloge, dodajte joj {c("->add($admin)")} ili {c("->add($employer)")}. Ako čita ili menja podatke firme, pre toga dodajte {c("->add($company)")}.</li>
<li>Samo ako ruta mora da radi bez prijave, dodajte je u {c("$ignorePath")}.</li>
</ol>
''')

page("api-documentation.html", f'''
<p>API je koristan onoliko koliko je dobra njegova dokumentacija. Naša je napisana kao anotacije pored koda i prikazana u Swagger UI-ju, gde možete i da isprobate svaki zahtev.</p>
{pipe([("php","Anotacije","u WebAPIController"),("openapiinitiative","OpenAPI specifikacija","GET /openapi.json"),("swagger","Swagger UI","/swagger/")])}
{h2("what-this-covers", "Šta ovde nalazite")}
{chapter([("swagger-php.html","openapiinitiative","Pisanje anotacija i isporučivanje specifikacije iz Slima."),("swagger-ui.html","swagger","Prijava, isprobavanje zahteva i pretraga endpointa.")])}
<p>Kompletan spisak ruta, kao i to koja stara ruta odgovara kojoj novoj, nalazi se u <a href="{README_API}">README-ju</a>.</p>
''')

page("swagger-php.html", f'''
{h2("1-install", "1. Instalirajte zavisnosti")}
{code("bash", "composer require zircote/swagger-php\ncomposer require doctrine/annotations")}
<p>swagger-php čita PHPDoc komentare i od njih pravi OpenAPI dokument. Da bi razumeo {c("@OA")} tagove, potreban mu je {c("doctrine/annotations")}; bez njega skeniranje ne pronađe ništa, čak i kada je sve ostalo ispravno.</p>
{h2("2-describe-api", "2. Opišite API")}
<p>Iznad klase {c("WebAPIController")} opisujemo API kao celinu: ime i verziju, adresu servera i način prijave:</p>
{code("php", '''use OpenApi\\Annotations as OA;

/**
 * @OA\\Info(title="Inventory management system API", version="1.1.0")
 * @OA\\Server(url=MAIN_URL, description="API server")
 * @OA\\SecurityScheme(
 *     securityScheme="bearerAuth",
 *     type="http",
 *     scheme="bearer",
 *     bearerFormat="JWT"
 * )
 */
class WebAPIController { /* ... */ }''')}
{h2("3-annotate", "3. Anotirajte svaki endpoint")}
<p>Svaka metoda kontrolera dobija anotaciju odmah iznad sebe. Uvek popunite i {c("summary")} (kratak naslov) i {c("description")} (šta radi):</p>
{code("php", '''/**
 * @OA\\Get(
 *     path="/api/rooms/{room_id}/items",
 *     operationId="getItemsByRoom",
 *     summary="List items in a room",
 *     description="Returns all items in the given room.",
 *     tags={"Items"},
 *     @OA\\Parameter(name="room_id", in="path", required=true, @OA\\Schema(type="string")),
 *     @OA\\Response(response="200", description="Items in the room"),
 *     security={{"bearerAuth": {}}}
 * )
 */
public function getItemsByRoom(Request $request, Response $response, array $args): Response''')}
{note("Držite svaku anotaciju pored njene metode. Kada su u zasebnom fajlu, brzo se raziđu sa kodom.", "tip")}
{h2("4-serve", "4. Isporučite specifikaciju iz Slima")}
<p>Jedna ruta pretvara anotacije u JSON:</p>
{code("php", '''$app->get('/openapi.json', [API::class, 'getOpenApiSpec']);   // živa specifikacija za Swagger UI''')}
<p>{c("/openapi.json")} poziva {c("OpenApi\\Generator::scan()")}, koji čita svaki PHP fajl u {c("src/")} i sakuplja anotacije. To potraje (oko 0,6 s u Dockeru), previše da bi se ponavljalo za svakog posetioca. Zato ruta čuva rezultat u {c("public/swagger/openapi.json")} i koristi taj fajl kao <i>keš</i>:</p>
<ol class="steps">
<li>Pronalazi najnovije vreme izmene među PHP fajlovima u {c("src/")}.</li>
<li>Ako je sačuvani {c("openapi.json")} noviji od toga, od poslednjeg skeniranja se ništa nije promenilo, pa šalje sačuvani fajl. To traje nekoliko milisekundi.</li>
<li>Ako je neki izvorni fajl noviji, ili sačuvana specifikacija još ima adresu servera sa neke druge mašine (njen URL u {c("servers")} se ne poklapa sa {c("MAIN_URL_BE")}), skenira ponovo, čuva novu specifikaciju i šalje je.</li>
</ol>
{code("php", '''if (is_file($specFile) && filemtime($specFile) > $latestChange) {
    $cached = file_get_contents($specFile);
    $serverUrl = json_decode($cached, true)['servers'][0]['url'] ?? null;
    if ($serverUrl === $_ENV['MAIN_URL_BE'])
        return $cached;                       // ništa se nije promenilo: koristi keš
}

$openapi = Generator::scan([$srcDir])->toJson();
file_put_contents($specFile, $openapi, LOCK_EX);  // sačuvaj za sledeći zahtev
return $openapi;''', "src/Controllers/WebAPIController.php (skraćeno)")}
<p>Tako Swagger UI uvek prikazuje kod onakav kakav je sada: prvi posetilac posle izmene sačeka trenutak, a svi ostali dobijaju brzu kopiju. Fajl je i u Gitu, pa svako može da pročita specifikaciju bez pokretanja API-ja. U Dockeru PHP kontejner piše svoju kopiju unutar image-a, a ne u vaš folder.</p>
{note(f"Ovaj projekat je ranije imao javnu rutu {c('GET /generate-docs')}, koja je pri svakom pozivu ponovo skenirala kod. Zvuči bezazleno, ali svako je mogao da je poziva u petlji i da server drži zauzetim skeniranjem i pisanjem fajlova. Ponovno pravljenje samo kada se kod promeni daje isti rezultat, a nema više šta da se zloupotrebi. Dobro pravilo: javni zahtev nikad ne sme da natera server da na zahtev radi skup posao.", "warn")}
{h2("5-swagger-ui", "5. Usmerite Swagger UI na specifikaciju")}
<p>Fajlovi Swagger UI-ja su u {c("public/swagger/")}. U {c("swagger-initializer.js")} opcija {c("url")} pokazuje na našu rutu umesto na primer-API Petstore:</p>
{code("php", '''window.ui = SwaggerUIBundle({
    url: new URL("../openapi.json", window.location.href).href,
    dom_id: "#swagger-ui",
    displayRequestDuration: true,
    filter: true,
});''', "public/swagger/swagger-initializer.js")}
{h2("possible-errors", "Moguće greške")}
<p><b>Required @OA\\Info() not found.</b> Skeniranje nije stiglo do kontrolera ili klasa ne može da se učita. Proverite namespace i pokrenite {c("composer dump-autoload")}.</p>
<p><b>Unable to merge @OA\\Get.</b> Dve anotacije imaju istu putanju i metodu. Proverite njihov {c("path")}.</p>
<p><b>Skipping unknown \\SomeClass.</b> Klasa koja se koristi u anotaciji ne može da se pronađe. Pogledajte <a href="https://zircote.github.io/swagger-php/guide/faq.html">swagger-php FAQ</a>.</p>
{h2("references", "Izvori")}
<p><a href="https://zircote.github.io/swagger-php/">swagger-php vodič</a>, <a href="https://zircote.github.io/swagger-php/reference/annotations.html">referenca anotacija</a>, <a href="https://swagger.io/tools/swagger-ui/">Swagger UI</a>.</p>
''')

page("swagger-ui.html", f'''
<p>Dok stek radi, otvorite <a href="http://localhost:8000/swagger/">localhost:8000/swagger/</a>. Svi endpointi su poređani po temama, sa parametrima, telom zahteva i mogućim odgovorima.</p>
{h2("1-log-in", "1. Prijavite se")}
<p>Većini endpointa treba token. Otvorite {c("POST /api/auth/login")}, kliknite <b>Try it out</b>, unesite mejl i lozinku i kliknite <b>Execute</b>. Iskopirajte token iz odgovora, kliknite <b>Authorize</b> na vrhu stranice i nalepite ga. Od tog trenutka Swagger ga šalje uz svaki zahtev.</p>
{h2("2-try", "2. Isprobajte zahtev")}
<p>Otvorite bilo koji endpoint, kliknite <b>Try it out</b>, popunite parametre i kliknite <b>Execute</b>. Ispod odgovora videćete statusni kod, telo, zaglavlja i koliko je zahtev trajao.</p>
{h2("request-duration", "Koliko je trajalo?")}
<p><i>Request duration</i> ispod svakog odgovora je stvarno mrežno vreme: od trenutka kada je pregledač poslao zahtev do poslednjeg bajta odgovora. To je isti broj koji vidite na kartici Network u alatima za programere. Tipičan zahtev ka lokalnom Docker steku traje od 12 do 20 ms.</p>
<p>Swagger UI to sam po sebi ne radi tako. On pokreće štopericu kada kliknete <b>Execute</b> i zaustavlja je tek kada završi obradu odgovora. Tako se računa i njegov sopstveni posao, a kada je kartica u pozadini ili je računar zauzet, pregledač usporava tajmere. Viđali smo zahteve od 12 ms na mreži prikazane kao 100 ms i više, zbog čega smo u API-ju tražili problem kojeg nije bilo. Uz to, za odgovore sa greškom Swagger UI nije prikazivao trajanje uopšte, baš onda kada vam je najpotrebnije.</p>
<p>Mali plugin u {c("swagger-initializer.js")} rešava oba problema. Pregledači čuvaju zapis o vremenu za svaki zahtev koji stranica pošalje (<a href="https://developer.mozilla.org/en-US/docs/Web/API/Performance_API/Resource_timing">Resource Timing API</a>), a plugin čita zapis zahteva koji ste upravo poslali:</p>
{code("js", '''const entry = performance.getEntriesByType("resource")
    .filter((e) => e.name === href && e.startTime >= started - 1 && e.responseEnd > 0)
    .pop();
return entry ? Math.round(entry.responseEnd - entry.startTime) : null;''', "public/swagger/swagger-initializer.js (skraćeno)")}
<p>Ako pregledač nema zapis (što je retko), plugin se vraća na štopericu.</p>
{note("Opšta pouka: pre nego što nešto optimizujete, proverite da li je merenje tačno. Loš broj može da dođe i od onoga što meri.", "tip")}
{h2("3-search", "3. Pronađite endpoint")}
<p>Polje za pretragu na vrhu pretražuje putanje, metode, naslove, opise, operation id-jeve i tagove. Više reči sužava pretragu: svaka reč mora da se poklopi, pa {c("post users")} prikazuje POST endpointe za korisnike, a {c("delete room")} pronalazi endpointe koji brišu prostorije. Reči su na engleskom, kao i sama specifikacija.</p>
<p>Ugrađeni filter Swagger UI-ja poklapa samo imena tagova, pa pretraga za {c("password")} ne bi pronašla ništa. Naša pretraga je još jedan mali plugin u {c("swagger-initializer.js")}: zamenjuje Swagger UI-jevu funkciju {c("opsFilter")} funkcijom koja gleda ceo endpoint.</p>
{h2("errors", "Kako čitati greške")}
<p>Dva odgovora govore šta je API odlučio o vašem tokenu, a ne o vašim podacima:</p>
<div class="tbl"><table><tbody>
<tr><td>{c("401")}</td><td>Nema tokena, istekao je ili je neispravan. Prijavite se ponovo i kliknite <b>Authorize</b>.</td></tr>
<tr><td>{c("403")}</td><td>Token je u redu, ali vaša uloga ne sme da koristi ovaj endpoint ili id pripada drugoj firmi. Pogledajte poglavlje <a href="security.html">Bezbednost</a>.</td></tr>
<tr><td>{c("429")}</td><td>Previše neuspešnih prijava. Sačekajte onoliko sekundi koliko piše u zaglavlju {c("Retry-After")}.</td></tr>
</tbody></table></div>
{h2("upgrading", "Nadogradnja Swagger UI-ja")}
<p>Preuzmite novo izdanje sa <a href="https://github.com/swagger-api/swagger-ui/releases">GitHuba</a> i iskopirajte fajlove iz njegovog foldera {c("dist/")} u {c("public/swagger/")}, ali zadržite naš {c("swagger-initializer.js")}: u njemu su dodaci za pretragu i merenje vremena. Zatim povećajte brojeve {c("?v=")} u {c("index.html")}, da bi pregledači učitali nove fajlove. Projekat trenutno koristi verziju 5.36.0.</p>
''')

page("dashboard.html", f'''
<p>Uz API dolazi i mali kontrolni panel za administratore. To je mali statički sajt u {c("public/dash/")}, koji isporučuje isti nginx ili Apache kao i API, pa mu ne treba ni build ni dodatni server. Na jednom mestu administrator dobija svoj API token, isprobava endpointe u Swagger UI-ju i otvara dokumentaciju, bazu i aplikaciju.</p>
{pipe([("lock","Prijava","/dash/login/"),("jsonwebtokens","Admin JWT","POST /api/auth/admin/login"),("browser","sessionStorage","čuva se za ovu karticu"),("layout","Panel","/dash/")])}
{h2("signing-in", "Prijava")}
{shot("dashboard-login.webp", "Stranica za prijavu administratora: izometrijska ilustracija magacina levo i forma za prijavu desno", "Stranica za prijavu na <code>/dash/login/</code>.")}
<p>Otvorite <a href="http://localhost:8000/dash/login/">localhost:8000/dash/login/</a> i prijavite se administratorskim nalogom. Administratori se čuvaju u tabeli {c("admins")}, odvojeno od radnika, pa mejl i lozinka radnika ovde ne prolaze; radnici koriste aplikaciju InSystem.</p>
<p>Stare adrese i dalje rade: {c("/")} i {c("/login")} preusmeravaju na {c("/dash/login/")}, a {c("/dashboard")} na {c("/dash/")}. To su male Slim rute, pa obeleživači od pre nego što je panel prešao u {c("public/dash/")} i dalje rade.</p>
<p>Posle previše pogrešnih lozinki zaredom stranica prikazuje <i>Too many failed sign-in attempts</i>: prijava je na nekoliko minuta <a href="security.html#throttling">ograničena</a>.</p>
<p>Stranica šalje formu na {c("POST /api/auth/admin/login")} i vraćeni JWT čuva u pregledačevom {c("sessionStorage")}, pod ključem {c("token")}. To skladište pripada jednoj kartici: zatvaranjem kartice se odjavljujete, a druga kartica traži novu prijavu. Ako otvorite {c("/login")} dok ste prijavljeni, odmah vas prebacuje na panel.</p>
<p>Token važi 8 sati. Panel ga proverava jednom u minuti i vraća vas na stranicu za prijavu kada istekne.</p>
{h2("layout", "Raspored")}
<p>Bočna traka levo stoji na mestu, a prostor desno od nje prikazuje stranicu koju ste izabrali. Stavke u bočnoj traci grupisane su po tome šta otvaraju:</p>
<div class="tbl"><table>
<thead><tr><th>Grupa</th><th>Stavka</th><th>Otvara</th></tr></thead>
<tbody>
<tr><td>Main</td><td>Overview</td><td>Vaš token i prečice, unutar panela</td></tr>
<tr><td></td><td>API reference</td><td>Swagger UI, unutar panela</td></tr>
<tr><td>Docs</td><td>Project docs</td><td>Ovaj sajt na GitHub Pagesu, u novoj kartici</td></tr>
<tr><td></td><td>Legacy docs</td><td>Stariju Writerside dokumentaciju u {c("public/docs/")}</td></tr>
<tr><td>Infrastructure</td><td>phpMyAdmin</td><td>phpMyAdmin kontejner na portu 8080</td></tr>
<tr><td>Apps</td><td>InSystem app</td><td>React frontend, na adresi iz tvrdnje {c("aud")} u tokenu ({c("MAIN_URL_FE")})</td></tr>
</tbody></table></div>
<p>Stavke koje vode van panela otvaraju se u novoj kartici i pokazuju malu strelicu kada pređete mišem preko njih. Adresna traka pamti trenutnu stranicu ({c("#overview")} ili {c("#swagger")}), pa vas osvežavanje ostavlja tamo gde ste bili. Vaš mejl i dugme za odjavu su na dnu bočne trake.</p>
<p>Sam panel je na engleskom, pa su nazivi u tabeli ostavljeni onako kako ih vidite na ekranu.</p>
{h2("overview", "Overview")}
{shot("dashboard-overview.webp", "Stranica Overview: bočna traka levo, kartica sa API tokenom i dugmetom Copy, i tri kartice sa prečicama", "Overview, stranica na kojoj se panel otvara.")}
<p>Kartica <b>API token</b> prikazuje vaš JWT sa sakrivenom sredinom. <b>Copy</b> stavlja ceo token u clipboard, čak i na serverima sa običnim HTTP-om, gde pregledač ne dozvoljava svoj clipboard API. Ispod piše kada je token izdat i koliko mu je još ostalo; u poslednjih 30 minuta tačkica postaje narandžasta.</p>
<p>Tri kartice ispod su prečice do API reference, ove dokumentacije i aplikacije InSystem.</p>
{h2("api-reference", "API reference")}
{shot("dashboard-api-reference.webp", "Stranica API reference: Swagger UI unutar kontrolnog panela, sa poljem za pretragu endpointa i endpointima FirebaseStorage", "Swagger UI unutar panela.")}
<p>Ovo je isti Swagger UI kao na {c("/swagger/")} (pogledajte <a href="swagger-ui.html">Rad sa Swagger UI-jem</a>), samo prikazan unutar panela. Učitava živu specifikaciju sa {c("/openapi.json")}, pa se uvek poklapa sa kodom. Ta ruta održava {c("public/swagger/openapi.json")} kao svoj keš: u repozitorijumu kada API radi iz vašeg foldera, unutar kontejnera kada radi u Dockeru.</p>
<p>Da biste pozivali zaštićene endpointe, iskopirajte token na stranici Overview, kliknite <b>Authorize</b> u Swagger UI-ju i nalepite ga.</p>
{h2("signing-out", "Odjava")}
{shot("dashboard-sign-out.webp", "Dijalog za odjavu sa dugmadima Cancel i Sign out", "Pre odjave panel pita da li ste sigurni.", 400)}
<p>Dugme pored vašeg mejla pre odjave traži potvrdu. <b>Cancel</b>, {c("Esc")} ili klik van dijaloga ga zatvaraju. <b>Sign out</b> briše token iz kartice i vraća vas na {c("/dash/login/")}.</p>
{note("JWT ne može da se povuče: odjava ga samo zaboravlja u ovom pregledaču. Svako ko je iskopirao token može da ga koristi dok ne istekne, zato ga čuvajte kao lozinku.", "warn")}
{h2("files", "Fajlovi")}
<div class="tbl"><table><tbody>
<tr><td>{c("public/dash/login/index.html")}</td><td>Stranica za prijavu, uključujući ilustraciju magacina, koju crta mala skripta</td></tr>
<tr><td>{c("public/dash/index.html")}</td><td>Bočna traka, dijalog za odjavu i okvir u koji se učitavaju stranice</td></tr>
<tr><td>{c("public/dash/homepage.html")}</td><td>Stranica Overview</td></tr>
<tr><td>{c("public/dash/assets/admin.css")}</td><td>Boje, fontovi i dugmad zajednički za sve stranice</td></tr>
<tr><td>{c("public/dash/assets/admin.js")}</td><td>{c("AdminSession")}: čita, čuva i briše token i dekodira njegov sadržaj</td></tr>
<tr><td>{c("public/dash/assets/login.*")}, {c("dashboard.*")}, {c("homepage.*")}</td><td>Skripta i stilovi svake stranice; tu je i ikonica</td></tr>
<tr><td>{c("public/dash/.htaccess")}</td><td>Zaglavlje Content-Security-Policy na Apacheu (uz Docker je u {c("docker/nginx/default.conf")})</td></tr>
</tbody></table></div>
{h2("csp", "Content-Security-Policy")}
<p>Panel drži administratorski token, ključ celog sistema. Kada bi napadač ikad uspeo da podmetne svoju skriptu u neku od njegovih stranica (napad koji se zove <i>cross-site scripting</i>, ili XSS), ta skripta bi mogla da pročita token i pošalje ga nekud. Pažljivo escapovanje podataka je prva odbrana. Content-Security-Policy je druga, za slučaj da prva negde zakaže.</p>
<p>Content-Security-Policy (CSP) je zaglavlje koje server šalje uz stranicu. Njime pregledaču kaže odakle stranica sme da učitava sadržaj, a pregledač odbija sve ostalo. Naš, malo skraćen:</p>
{code("text", '''Content-Security-Policy: default-src 'self'; script-src 'self';
    style-src 'self' https://fonts.googleapis.com; font-src https://fonts.gstatic.com;
    img-src 'self' data:; frame-src 'self'; frame-ancestors 'self'; ...''', "Zaglavlje")}
<div class="tbl"><table><tbody>
<tr><td>{c("script-src 'self'")}</td><td>Skripte se pokreću samo iz fajlova sa ovog sajta. Skripte upisane u sam HTML ({c("<script>...</script>")}, {c('onclick="..."')}) se uopšte ne izvršavaju, a podmetnuta skripta je baš takva</td></tr>
<tr><td>{c("style-src")}, {c("font-src")}</td><td>Stilovi sa ovog sajta i iz Google Fonts, fontovi iz Google Fonts. Bez atributa {c("style=")}</td></tr>
<tr><td>{c("frame-src 'self'")}</td><td>Panel u svom okviru sme da prikazuje samo sopstvene stranice (Overview, Swagger UI)</td></tr>
<tr><td>{c("frame-ancestors 'self'")}</td><td>Nijedan drugi sajt ne sme da prikaže panel u okviru, čime se sprečavaju trikovi sa nevidljivom dugmadi postavljenom preko njega (<i>clickjacking</i>)</td></tr>
</tbody></table></div>
<p>Kada pregledač nešto blokira, to javlja u konzoli alata za programere, zajedno sa pravilom koje je to blokiralo. Ako u panelu nešto prestane da radi posle izmene, tu prvo pogledajte.</p>
<p>Zato nijedna stranica nema kod upisan u HTML: svaka učitava sopstveni {c(".js")} i {c(".css")} iz {c("public/dash/assets/")}. Neka tako i ostane. Nova stranica tamo dobija svoje fajlove, a novi spoljni izvor (drugi servis za fontove, skripta sa CDN-a) mora da se doda u politiku u {c("docker/nginx/default.conf")} i u {c("public/dash/.htaccess")}, inače ga pregledač blokira i to prijavi u konzoli.</p>
{h2("changing-it", "Dodavanje stranice ili linka")}
<p>Dva objekta na vrhu {c("public/dash/assets/dashboard.js")} određuju šta bočna traka radi:</p>
{code("js", '''const LINKS = {
    docs: "https://bxstefan.github.io/inventory-system-backend/",
    legacy: "/docs/",
    pma: `${location.protocol}//${location.hostname}:8080/`,
    app: session?.aud || "http://localhost:3000",
};
const VIEWS = {
    overview: { src: "homepage.html", title: "Overview" },
    swagger: { src: "/swagger/", title: "API reference" },
};''', "public/dash/assets/dashboard.js")}
<ul>
<li><b>Link ka drugom sajtu:</b> dodajte {c('<a class="nav-item">')} u bočnu traku i podesite mu {c("href")} iz novog unosa u {c("LINKS")}, kao kod postojećih.</li>
<li><b>Stranica unutar panela:</b> dodajte HTML fajl pored {c("homepage.html")}, njenu skriptu i stilove u {c("public/dash/assets/")}, unos u {c("VIEWS")} koji pokazuje na nju i dugme u bočnoj traci sa odgovarajućim {c("data-view")}.</li>
<li><b>phpMyAdmin na drugom portu:</b> ako ste u {c(".env")} podesili {c("PMA_HOST_PORT")}, promenite {c("8080")} i u linku {c("pma")}.</li>
</ul>
''')

page("security.html", f'''
<p>Naša React aplikacija ljudima prikazuje samo dugmad koju smeju da pritisnu. To je lepo ponašanje, a ne zaštita. Svako može da otvori alate za programere u pregledaču, iskopira zahtev, promeni neki broj i pošalje ga ponovo, ili da potpuno zaobiđe aplikaciju i razgovara sa API-jem preko {c("curl")}-a. Zato sam API mora za svaki zahtev da odluči da li će na njega odgovoriti.</p>
<p>Ova stranica prati zahtev kroz provere na koje nailazi, a zatim gleda server oko API-ja. Svaki deo kaže šta bi moglo da pođe po zlu bez te provere, jer je to najlakši način da se zapamti zašto ona postoji.</p>
{pipe([("browser","Zahtev",""),("clock","Ograničenje","samo za prijavu"),("jsonwebtokens","Token","ko ste vi?"),("shield","Uloga","sme li vaša uloga ovo?"),("table","Firma","jesu li to podaci vaše firme?"),("cog","Servis","obavlja posao")])}
{h2("think-like-an-attacker", "Razmišljajte kao napadač")}
<p>Zamislite Anu, poslodavca u firmi 1. Njena aplikacija briše prostoriju ovim zahtevom:</p>
{code("bash", """curl -X DELETE https://api.example.com/api/rooms/7 \\
     -H "Authorization: Bearer <Anin token>\"""")}
<p>Šta ako promeni {c("7")} u {c("8")}, prostoriju koja pripada drugoj firmi? Ili ako radnik iskopira zahtev i pošalje ga sa svojim tokenom? Ili ako pokuša neko ko uopšte nema nalog? Svaka od provera ispod odgovara na jedno od ovih pitanja.</p>
{h2("token", "1. Token: ko ste vi?")}
<p>Kada se prijavite, API vam daje <b>JWT</b> (JSON Web Token). U njemu je nekoliko podataka o vama, recimo vaš id i uloga, a potpisan je sa {c("JWT_SECRET")} iz {c(".env")}. JWT možete da pročitate (nalepite ga na <a href="https://jwt.io/">jwt.io</a>), ali ne možete da ga promenite: izmena i jednog slova kvari potpis, a API ga odbija sa {c("401 Unauthorized")}.</p>
<p>Svaka ruta pod {c("/api")} traži ispravan token, osim onih nekoliko navedenih u {c("$ignorePath")} u {c("app/config/config.php")}: sve pod {c("/api/auth")} (prijava, registracija, aktivacija naloga, promena zaboravljene lozinke) i dnevni poziv za podsetnike. Kako je middleware podešen, prikazano je u delu <a href="layers.html#authorization">Kome treba token</a>.</p>
{h2("roles", "2. Uloge: smete li to?")}
<p>Ispravan token dokazuje ko ste, a ne šta smete. To kaže tvrdnja {c("role")} u tokenu:</p>
<div class="tbl"><table>
<thead><tr><th>Uloga</th><th>Ko</th><th>Sme da koristi</th></tr></thead>
<tbody>
<tr><td>{c("admin")}</td><td>Ljudi koji vode sistem, čuvaju se u tabeli {c("admins")}</td><td>Sve, za svaku firmu: firme, korisnike, logove</td></tr>
<tr><td>{c("employer")}</td><td>Rukovodilac firme</td><td>Prostorije, predmete, timove i zadatke svoje firme</td></tr>
<tr><td>{c("worker")}</td><td>Onaj ko radi popis</td><td>Svoje zadatke i profil, i skeniranje predmeta</td></tr>
</tbody></table></div>
<p>Provera je u {c("app/middleware/role.php")}. To je funkcija koja prima dozvoljene uloge i vraća middleware:</p>
{code("php", src("app/middleware/role.php"), "app/middleware/role.php")}
<p>{c("routes.php")} od nje pravi dva middleware-a, {c("$admin")} i {c("$employer")} (poslodavac ili admin), i kači ih pomoću {c("->add()")} na rute kojima trebaju. Radnik koji pokuša da napravi prostoriju dobija:</p>
{code("json", '''{
    "status": 403,
    "message": "Forbidden",
    "description": "Your account is not allowed to use this endpoint"
}''', "403 Forbidden")}
{note(f"Uloga se čita iz tokena, koji je API sam potpisao. Nikad je ne uzimajte iz tela zahteva ili query stringa: tada bi svako mogao jednostavno da pošalje {c('role=admin')}.", "warn")}
{h2("company", "3. Firma: jesu li to vaši podaci?")}
<p>Vratimo se Ani. Ona je poslodavac, pa joj provera uloge dozvoljava da briše prostorije. Ali prostorija 8 pripada drugoj firmi. Bez još jedne provere mogla bi da je obriše, ili da čita tuđe predmete samo tako što redom menja id-jeve. Ova vrsta greške je toliko česta da ima ime: <i>insecure direct object reference</i>, ili IDOR.</p>
<p>{c("app/middleware/company.php")} zatvara tu rupu. Pre nego što zahtev stigne do kontrolera, on:</p>
<ol class="steps">
<li>sakuplja svaki id koji se pominje u zahtevu, u putanji, query stringu i telu: {c("company_id")}, {c("worker_id")}, {c("room_id")}, {c("item_id")}, {c("team_id")}, {c("task_id")} i svaki id u listi {c("workers_ids")};</li>
<li>pita bazu kojoj firmi pripada svaki od njih, malim upitima iz {c("Repositories\\AccessRepository")};</li>
<li>pronalazi firmu samog pozivaoca, takođe u bazi;</li>
<li>propušta zahtev samo ako se sve poklapa. U suprotnom odgovara sa {c("403")} i porukom <i>This record belongs to another company</i>.</li>
</ol>
<p>Administratori preskaču ovu proveru, jer brinu o svim firmama. Nekoliko detalja je namerno takvo:</p>
<ul>
<li><b>Firma pozivaoca se čita iz baze, a ne iz tokena.</b> Token važi satima. Ako neko u međuvremenu pređe u drugu firmu, baza to već zna, a token ne.</li>
<li><b>I id koji ne postoji dobija 403</b>, a ne 404. Inače bi se kroz telo zahteva mogla napraviti prostorija za id firme koji nije vaš, a svako bi mogao da otkrije koji id-jevi postoje, posmatrajući koji se odgovori razlikuju.</li>
<li><b>Proverava se i telo zahteva.</b> Bez toga bi Ana mogla da napravi tim u firmi 1 i da u njega preko {c("workers_ids")} ubaci radnika iz firme 2.</li>
</ul>
<p>Većina ruta koje diraju podatke firme ima ovu proveru, zajedno sa proverom uloge:</p>
{code("php", '''$app->delete('/api/rooms/{room_id}', [API::class, 'deleteRoom'])->add($company)->add($employer);''', "app/config/routes.php")}
{note(f"Slim pokreće middleware rute obrnutim redom: onaj dodat poslednji izvršava se prvi. Zato se ovde provera uloge izvršava pre provere firme, pa radnik ne izazove ni upit ka bazi.", "tip")}
{h2("self", "4. Samo vi")}
<p>Neke stvari pripadaju osobi, a ne firmi. Anin kolega radi u istoj firmi, ali ipak ne sme da joj promeni lozinku ili obriše profilnu sliku. Takve rute koriste {c("$self")}, proveru firme sa još jednim pravilom: {c("{worker_id}")} u putanji mora da bude id samog pozivaoca.</p>
{code("php", '''$app->put('/api/users/{worker_id}/password', [API::class, 'setNewPassword'])->add($self);''', "app/config/routes.php")}
<p>Pošto se proverava i telo, ni {c("PUT /api/users/{worker_id}/profile")} ne može da se iskoristi da sebe prebacite u drugu firmu slanjem drugačijeg {c("company_id")}.</p>
{h2("throttling", "5. Ograničavanje prijava: kočnica za pogađanje")}
<p>Forma za prijavu odgovara na jedno pitanje: da li je ova lozinka tačna? Bez ograničenja, program može da je pita hiljadu puta u minuti, redom sa spiska čestih lozinki. To je <i>brute-force</i> napad i slabe lozinke mu brzo podlegnu.</p>
<p>Obe rute za prijavu imaju {c("app/middleware/throttle.php")}. On broji neuspešne prijave u poslednjih 15 minuta:</p>
<div class="tbl"><table>
<thead><tr><th>Ograničenje</th><th>Sprečava</th></tr></thead>
<tbody>
<tr><td>5 neuspeha za jedan mejl sa jedne IP adrese</td><td>Pogađanje lozinke jedne osobe</td></tr>
<tr><td>20 neuspeha sa jedne IP adrese, za bilo koje mejlove</td><td>Isprobavanje jedne česte lozinke na mnogo naloga</td></tr>
</tbody></table></div>
<p>Kada se ograničenje pređe, API lozinku više ni ne proverava. Odgovara sa {c("429 Too Many Requests")}, a zaglavlje {c("Retry-After")} kaže koliko sekundi treba čekati:</p>
{code("text", '''HTTP/1.1 429 Too Many Requests
Retry-After: 742
Content-Type: application/json

{"status":429,"message":"Too Many Requests","description":"Too many failed sign-in attempts. Try again in 13 minutes."}''', "Odgovor")}
<p>Uspešna prijava briše brojač za taj mejl. Zašto jednostavno ne zaključati nalog posle pet pogrešnih lozinki? Zato što bi onda svako ko zna vaš mejl mogao da vas zaključa, samo tako što namerno kuca pogrešne lozinke. Kada je brojanje vezano za IP adresu, napadač uglavnom zaključava samog sebe.</p>
<p>Brojači su mali JSON fajlovi u sistemskom privremenom folderu, pa nije potrebna tabela u bazi. Važe za jedan server, a u Dockeru nestaju kada se PHP kontejner ponovo napravi, što je za prozor od 15 minuta sasvim u redu.</p>
{note(f"Ograničenje koristi {c('REMOTE_ADDR')}, adresu onoga ko je otvorio vezu, i ignoriše zaglavlje {c('X-Forwarded-For')}, jer klijent u zaglavlje može da upiše bilo šta. Međutim, iza reverse proxyja kao što je Caddy, veza dolazi od proxyja, pa svi posetioci izgledaju kao ista adresa i ograničenje po IP-u sve ih broji zajedno. Uobičajeno rešenje je verovati prosleđenoj adresi od sopstvenog proxyja (i samo od njega); nginx-ov <a href='https://nginx.org/en/docs/http/ngx_http_realip_module.html'>realip modul</a> radi baš to.")}
{h2("report", "6. Escapovanje: izveštaj o zadatku")}
<p>{c("GET /api/tasks/{task_id}/report")} pravi PDF od zadatka. Servis popunjava HTML šablon imenom firme, nazivima predmeta, napomenama i slikama, a biblioteka {c("dompdf")} to iscrtava. Te vrednosti su uneli korisnici. Kada bi se ubacile u HTML takve kakve jesu, predmet nazvan {c("<h1>Hello</h1>")} pretvorio bi se u naslov, a adresa slike kao {c("file:///etc/passwd")} naterala bi server da sopstvene fajlove učita u PDF.</p>
<p>Zato se svaka vrednost <b>escapuje</b> pre nego što uđe u HTML, a slike se učitavaju samo sa {c("http")} ili {c("https")} adresa:</p>
{code("php", '''$e = fn($value) => htmlspecialchars((string)$value, ENT_QUOTES | ENT_HTML5, 'UTF-8');

$picture = (string)$item['additional_picture'];
$image = $e(preg_match('#^https?://#i', $picture) ? $picture : "https://placehold.co/100");
$itemName = $e($item['item_name']);''', "src/Services/TasksServices.php (skraćeno)")}
<p>{c("htmlspecialchars")} pretvara {c("<")} u {c("&lt;")} i tako dalje, pa se tekst prikazuje kao tekst i nikad se ne čita kao markup. Ruta za izveštaj traži i token, ulogu poslodavca i proveru firme: ranije je svako mogao da preuzme izveštaj bilo koje firme samo pogađanjem id-ja zadatka.</p>
{note("Pravilo palca: escapujte u trenutku kada podatke ubacujete u drugi jezik (HTML, SQL, shell komandu), i to za taj jezik. Za SQL repozitorijumi koriste prepared statements, koji rade isti posao.", "tip")}
{h2("ports", "7. Portovi: samo ono što mora da bude javno")}
<p>Svaki otvoren port su vrata na koja neko može da pokuca. Baza koja odgovara celom internetu za nekoliko sati dobije botove koji pogađaju lozinke. Zato stekovi otvaraju što je manje moguće:</p>
<div class="tbl"><table>
<thead><tr><th></th><th>Razvoj</th><th>Produkcija</th></tr></thead>
<tbody>
<tr><td>API (nginx)</td><td>{c("8000")}, da biste ga otvorili u pregledaču</td><td>{c("127.0.0.1:8000")}, sa njim razgovara samo Caddy na istom serveru</td></tr>
<tr><td>MariaDB</td><td>{c("127.0.0.1:3306")}</td><td>nije objavljena; PHP kontejner do nje stiže kroz Dockerovu mrežu</td></tr>
<tr><td>phpMyAdmin</td><td>{c("127.0.0.1:8080")}</td><td>ugašen; kada se pokrene, {c("127.0.0.1:8080")}, kroz SSH tunel</td></tr>
</tbody></table></div>
<p>Šta tu radi {c("127.0.0.1")}? U Compose fajlu port zapisan kao {c('"3306:3306"')} sluša na svakoj mreži na koju je računar povezan, pa može da se poveže svako na istom Wi-Fi-ju, a na serveru ceo internet. Zapisan kao {c('"127.0.0.1:3306:3306"')}, sluša samo na samoj mašini.</p>
{code("bash", '''ports:
  - "127.0.0.1:${DB_HOST_PORT:-3306}:3306"   # samo ovaj računar
# - "3306:3306"                             # cela mreža: nemojte''', "compose.dev.yaml")}
{note(f"Firewall kao što je {c('ufw')} vas ovde neće spasiti. Docker za objavljene portove piše sopstvena pravila u firewallu, i ona idu pre ufw-ovih. Port objavljen na svim adresama otvoren je čak i kada ufw kaže da je zatvoren. Ono što ga zaista čuva privatnim je vezivanje za {c('127.0.0.1')}.", "warn")}
{h2("telling-less", "8. Napadaču što manje informacija")}
<p>Detaljne poruke o greškama i brojevi verzija pomažu vama pri debagovanju, ali isto toliko pomažu i napadačima: broj verzije im kaže koje poznate propuste da isprobaju. U produkciji:</p>
<ul>
<li>{c("IS_DEV=false")} u {c(".env")} znači da greške vraćaju običan <i>500</i> umesto izuzetka, fajla i reda.</li>
<li>PHP image koristi PHP-ov {c("php.ini-production")}, koji ne ispisuje greške u odgovore, a {c("expose_php = Off")} uklanja zaglavlje {c("X-Powered-By: PHP/8.2.x")}.</li>
<li>nginx ima {c("server_tokens off")}, pa piše {c("Server: nginx")} bez verzije.</li>
</ul>
<p>Sakrivanje verzija ne zamenjuje redovno ažuriranje softvera, ali nema razloga da se ta informacija deli.</p>
{h2("smaller-things", "Sitnice koje se saberu")}
<ul>
<li><b>Nema rute koja na zahtev ponovo pravi dokumentaciju.</b> Ranije je postojala javna ruta {c("GET /generate-docs")}, koja je pri svakom pozivu skenirala kod i pisala fajl. Svako je mogao da je poziva u petlji i drži server zauzetim. Sada {c("/openapi.json")} ponovo pravi specifikaciju samo kada se kod promeni, pogledajte <a href="swagger-php.html#4-serve">SwaggerPHP korak po korak</a>.</li>
<li><b>Logovi ne mogu da se falsifikuju.</b> {c("POST /api/logs/access")} upisuje zapis o prijavi. Ranije je bio javan, pa je svako mogao da napuni log izmišljenim zapisima. Sada sme da ga pozove samo administrator. Ruta za prijavu radnika ionako sama beleži svaki pokušaj.</li>
<li><b>Admin panel ima Content-Security-Policy</b>, pa skripta podmetnuta u njega ne može da se izvrši. Pogledajte <a href="dashboard.html#csp">Admin panel</a>.</li>
<li><b>Tajne ne ulaze ni u image-e ni u Git.</b> {c(".env")} i {c("firebase.json")} su navedeni u {c(".dockerignore")} i {c(".gitignore")}, a u kontejner se montiraju samo za čitanje.</li>
</ul>
{h2("checklist", "Spisak za proveru novog endpointa")}
<ol class="steps">
<li>Da li mu treba prijava? Skoro uvek da. Ne dodajte ga u {c("$ignorePath")}.</li>
<li>Koje uloge smeju da ga pozovu? Dodajte {c("->add($admin)")} ili {c("->add($employer)")}, ili ništa ako sme svaki prijavljeni korisnik.</li>
<li>Da li prima id podataka neke firme? Dodajte {c("->add($company)")}, ili {c("->add($self)")} za stvari koje pripadaju jednoj osobi. Nova vrsta id-ja traži svoj upit u {c("AccessRepository::COMPANY_OF")}.</li>
<li>Da li korisnički unos završava u HTML-u, PDF-u ili mejlu? Escapujte ga.</li>
<li>Isprobajte ga sa tokenom pogrešne uloge i sa id-jem iz druge firme. Oba puta treba da dobijete 403.</li>
</ol>
''')

page("deployment.html", f'''
<p>API na server možete postaviti na dva načina. Izaberite onaj koji odgovara serveru koji imate.</p>
{h2("what-this-covers", "Šta ovde nalazite")}
{chapter([("deploy-build-script.html","apache","Deljeni hosting sa PHP-om i Apacheom: napravite čistu kopiju i otpremite je."),("build-script.html","box","Objašnjenje svakog reda bin/build.sh."),("deploy-docker.html","docker","Sopstveni Linux server: povucite kod Gitom i pokrenite iste kontejnere kao kod kuće.")])}
{h2("which-one", "Koji da izaberem?")}
<div class="tbl"><table>
<thead><tr><th></th><th>Pomoću build skripte</th><th>Docker na VPS-u</th></tr></thead>
<tbody>
<tr><td>Server</td><td>Deljeni hosting sa PHP 8.2, Apacheom i MySQL-om</td><td>Bilo koji Linux server na koji možete preko SSH-a</td></tr>
<tr><td>Kako kod dospe na server</td><td>Napravite {c("build/")} i otpremite ga preko FTP-a ili SFTP-a</td><td>Server ga povlači Gitom</td></tr>
<tr><td>Baza</td><td>MySQL ili MariaDB hosting firme</td><td>MariaDB kontejner</td></tr>
<tr><td>Ažuriranje</td><td>Ponovni build i otpremanje</td><td>{c("git pull")} i novi build kontejnera</td></tr>
</tbody></table></div>
<p>Ako vam škola ili hosting firma daju hosting nalog sa kontrolnim panelom, koristite build skriptu. Ako iznajmite mali VPS, Docker je na duže staze jednostavniji, jer server pokreće tačno ono što ste testirali lokalno.</p>
''')

page("deploy-build-script.html", f'''
<p>Ne želite da na server otpremite ceo razvojni folder: testovi, Docker fajlovi i razvojni paketi tamo nemaju šta da traže. {c("bin/build.sh")} pakuje čistu kopiju u {c("build/")}, spremnu za otpremanje na deljeni hosting.</p>
{pipe([("file","Kopiranje fajlova","app, public, src…"),("composer","composer install","bez razvojnih paketa"),("cog","Izmena .env","produkcijske vrednosti"),("upload","Otpremanje","FTP, SFTP…")])}
{h2("1-build-vars", "1. Podesite produkcijske vrednosti")}
<p>Server ima drugu bazu i druge adrese. Iskopirajte {c("bin/example.build-vars.sh")} u {c("bin/build-vars.sh")} (Git ga ignoriše) i popunite ga:</p>
{code("bash", """ENV_DB_USER="DB_USER"            # ime promenljive u .env
NEW_DB_USER="production_user"    # vrednost za server

ENV_URL_FE="MAIN_URL_FE"
NEW_URL_FE="https://your-frontend.example\"""", "bin/build-vars.sh")}
{note(f"Imena sa prefiksom {c('ENV_')} moraju tačno da se poklapaju sa imenima u {c('.env')}, inače vrednost neće biti zamenjena.")}
{h2("2-run", "2. Pokrenite build")}
<p>Skriptu pokrenite iz foldera {c("bin/")}, jer se ona pre kopiranja penje jedan folder iznad:</p>
{code("bash", "cd bin" + chr(10) + "./build.sh")}
{h2("3-upload", "3. Otpremite")}
<p>Kada skripta ispiše <i>Project is ready for deployment</i>, u {c("build/")} je sve što serveru treba. Otpremite njegov sadržaj u folder sajta (često {c("public_html")}) preko FTP-a ili SFTP-a. {c(".htaccess")} u korenu prosleđuje svaki zahtev u {c("public/")}, pa ostatak koda ostaje nedostupan.</p>
{h2("4-database", "4. Napravite bazu")}
<p>U kontrolnom panelu hostinga napravite bazu i korisnika, sa istim imenima i lozinkom koje ste upisali u {c("build-vars.sh")}, pa phpMyAdminom uvezite SQL dump. Otvorite {c("/swagger/")} na svom domenu i proverite da sve radi.</p>
{note(f"Želite da znate šta radi svaki red skripte ili da sami napišete sličnu? Pročitajte <a href='build-script.html'>Build skripta red po red</a>.", "tip")}
''')

page("deploy-docker.html", f'''
<p>Na VPS-u pokrećete isti Docker stek kao na svom računaru. Server povlači kod Gitom, Docker pokreće nginx, PHP i MariaDB, a Caddy ispred svega brine o HTTPS-u. Bez CI pipeline-ova i dodatnih servisa: običan Linux server.</p>
{pipe([("git","Git","povlači kod"),("ubuntu","Ubuntu server","vaš VPS"),("docker","Docker Compose","nginx, PHP, MariaDB"),("caddy","Caddy","HTTPS na portu 443"),("browser","Korisnici","api.example.com")])}
<p>Primeri koriste Ubuntu 24.04 i adresu {c("api.example.com")}; zamenite je svojim domenom.</p>
{h2("1-server", "1. Pripremite server")}
<p>Iznajmite mali VPS (1 procesor i 2 GB RAM-a su sasvim dovoljni) i usmerite domen na njega: dodajte {c("A")} zapis za {c("api.example.com")} sa IP adresom servera. Zatim se prijavite:</p>
{code("bash", "ssh your-user@api.example.com")}
{h2("2-install", "2. Instalirajte Docker, Git i Caddy")}
{code("bash", """sudo apt update
sudo apt install -y git caddy
curl -fsSL https://get.docker.com | sudo sh
sudo usermod -aG docker $USER""")}
<p>Poslednji red vam omogućava da pokrećete {c("docker")} bez {c("sudo")}. Da bi to proradilo, odjavite se i ponovo prijavite.</p>
{h2("3-clone", "3. Preuzmite kod")}
{code("bash", """git clone https://github.com/bxStefan/inventory-system-backend.git
cd inventory-system-backend""")}
{h2("4-configure", "4. Dodajte podešavanja i tajne")}
<p>Napravite {c(".env")} na serveru, isto kao <a href="docker.html#2-create-env">lokalno</a>, ali sa produkcijskim vrednostima:</p>
{code("ini", """IS_DEV=false
MAIN_URL_BE=https://api.example.com
MAIN_URL_FE=https://app.example.com
DB_HOST=mariadb
DB_USER=inventory
DB_PASSWORD=a-long-random-password""")}
<p>Izostavite red {c("COMPOSE_FILE")} iz {c(".env.example")}: bez njega Docker Compose koristi {c("compose.yaml")}, produkcijski stek. {c("firebase.json")} i dump baze nisu u Gitu, pa ih iskopirajte sa svog računara:</p>
{code("bash", """scp firebase.json your-user@api.example.com:inventory-system-backend/
scp dump.sql your-user@api.example.com:inventory-system-backend/docker/mariadb/init/""")}
{note(f"Podesite {c('IS_DEV=false')}. Inače odgovori sa greškom svakome pokazuju putanje fajlova i detalje koda.", "warn")}
{h2("5-stack", "5. Šta radi produkcijski stek")}
<p>{c("compose.yaml")} je napravljen za server na internetu. Pokreće iste programe kao stek za razvoj koji znate iz poglavlja <a href="docker.html#two-stacks">Pokretanje uz Docker</a>, ali sa drugačijim podešavanjima. Evo šta se menja i zašto:</p>
<div class="tbl"><table>
<thead><tr><th>Šta</th><th>Zašto</th></tr></thead>
<tbody>
<tr><td>nginx i PHP rade iz image-a napravljenih od repozitorijuma, sa kodom unutra. Iz foldera na serveru se čitaju samo {c(".env")} i {c("firebase.json")}, i to samo za čitanje</td><td>Server pokreće tačno ono što je napravljeno, i niko ne može da promeni kod koji radi izmenom fajla u folderu. Tajne ostaju van image-a</td></tr>
<tr><td>API sluša samo na {c("127.0.0.1:8000")}</td><td>Sa njim razgovara samo Caddy, na istom serveru, i dodaje HTTPS. Bez te adrese Docker bi otvorio port 8000 ka internetu mimo firewalla, a API bi bio dostupan i preko običnog HTTP-a</td></tr>
<tr><td>MariaDB nema objavljen port</td><td>Bazu koristi samo PHP kontejner, i do nje stiže unutar Dockerove mreže. Spolja niko ne može ni da pokuša sa lozinkom</td></tr>
<tr><td>phpMyAdmin se pokreće samo kada ga zatražite</td><td>Admin stranica za bazu je omiljena meta. Radi samo dok je koristite (pogledajte <a href="#phpmyadmin">ispod</a>)</td></tr>
<tr><td>{c("COMPOSER_NO_DEV=1")}: bez PHPUnita i ostalih razvojnih paketa</td><td>Manje koda na serveru, manje toga što može da pođe po zlu</td></tr>
<tr><td>PHP koristi {c("php.ini-production")} plus {c("docker/php/app.ini")}</td><td>Greške se beleže u log, a ne prikazuju posetiocima; nema PHP verzije u zaglavljima; OPcache nikad ponovo ne proverava fajlove, jer ne mogu da se promene (pogledajte <a href="docker-performance.html#the-fix">Zašto je Docker bio spor</a>)</td></tr>
<tr><td>{c("restart: unless-stopped")} na svakom servisu</td><td>Posle pada ili restarta servera kontejneri se sami ponovo pokreću</td></tr>
</tbody></table></div>
<p>Zašto je svaka od ovih stavki bitna, više piše u poglavlju <a href="security.html">Bezbednost</a>.</p>
{h2("6-start", "6. Pokrenite stek")}
<p>Prvi build traje nekoliko minuta, dok Docker preuzima PHP, a Composer instalira pakete:</p>
{code("bash", """docker compose up -d --build
docker compose ps""")}
<p>Sva tri kontejnera (nginx, php i mariadb) treba da budu u stanju running. {c("curl -I http://127.0.0.1:8000/swagger/")} na serveru treba da odgovori sa {c("200 OK")}. Sa vašeg računara ista adresa za sada ne odgovara, i tako i treba: do porta 8000 može samo sam server.</p>
{note(f"Želite prvo da isprobate produkcijski stek na svom Windows računaru? Pokrenite {c('docker compose -f compose.yaml up -d --build')} i otvorite {c('http://127.0.0.1:8000/swagger/')}. Koristite {c('127.0.0.1')}, a ne {c('localhost')}: stek sluša samo na IPv4, a Windows prvo pokušava IPv6 i čeka oko 200 ms pre nego što odustane, pa svaki zahtev izgleda sporo.", "tip")}
{h2("7-https", "7. Uključite HTTPS")}
<p>Caddy sam pribavlja i obnavlja besplatan sertifikat od Let's Encrypta. Zamenite sadržaj fajla {c("/etc/caddy/Caddyfile")} sledećim:</p>
{code("text", """api.example.com {
    reverse_proxy 127.0.0.1:8000
}""", "/etc/caddy/Caddyfile")}
{code("bash", "sudo systemctl reload caddy")}
<p>Otvorite {c("https://api.example.com/swagger/")} u pregledaču. Katanac znači da je uspelo.</p>
{h2("8-firewall", "8. Zatvorite sve ostalo")}
{code("bash", """sudo ufw allow OpenSSH
sudo ufw allow 80,443/tcp
sudo ufw enable""")}
<p>Otvoreni ostaju samo SSH i veb portovi. Port 80 je potreban Caddyju da bi dobio sertifikat i preusmerio posetioce na HTTPS.</p>
{note(f"ufw ne kontroliše portove koje Docker objavljuje: Docker ispred njega dodaje sopstvena pravila. Zato stek vezuje svoje portove za {c('127.0.0.1')} umesto da se oslanja na firewall. Proverite sa {c('docker compose ps')}: svaki objavljeni port treba da počinje sa {c('127.0.0.1:')}.", "warn")}
{h2("phpmyadmin", "Korišćenje phpMyAdmina")}
<p>phpMyAdmin se ne pokreće sa stekom. U {c("compose.yaml")} pripada <i>profilu</i> {c("tools")}: Compose preskače servise sa profilom osim ako taj profil ne navedete. Pokrenite ga kada vam zatreba, a posle ga zaustavite:</p>
{code("bash", """docker compose --profile tools up -d\ndocker compose --profile tools stop phpmyadmin""")}
<p>Sluša samo na samom serveru. Da biste ga otvorili, prosledite port preko SSH-a sa svog računara:</p>
{code("bash", "ssh -L 8080:127.0.0.1:8080 your-user@api.example.com")}
<p>{c("-L 8080:127.0.0.1:8080")} znači: slušaj na portu 8080 na mom računaru i sve što tamo stigne prenesi kroz šifrovanu SSH vezu na port 8080 na serveru. Dok je ta veza otvorena, <a href="http://localhost:8080">localhost:8080</a> na vašem računaru prikazuje phpMyAdmin sa servera, pa radi i link iz admin panela. Bez vašeg SSH ključa niko ne može da stigne do njega.</p>
{h2("updating", "Ažuriranje")}
<p>Kontejneri pokreću kod koji je bio u image-ima kada su napravljeni, pa sam {c("git pull")} ništa ne menja. Povucite kod, pa napravite novi build. Image-i se prave sa novim kodom, kontejneri se zamenjuju, a paketi se ponovo instaliraju samo ako se {c("composer.lock")} promenio:</p>
{code("bash", """git pull
docker compose up -d --build""")}
{h2("backups-and-cron", "Rezervne kopije i zakazani poslovi")}
<p>Redovno pravite kopiju baze. Ova komanda pravi dump sa podacima za prijavu koje kontejner već zna:</p>
{code("bash", """docker compose exec -T mariadb sh -c 'mariadb-dump -u"$MARIADB_USER" -p"$MARIADB_PASSWORD" "$MARIADB_DATABASE"' > backup-$(date +%F).sql""")}
<p>Mejlovi sa podsetnicima za zadatke šalju se kada nešto pozove {c("POST /api/tasks/reminders")}. Dodajte to u crontab servera ({c("crontab -e")}), da se pokreće svakog jutra u 8:</p>
{code("bash", "0 8 * * * curl -fsS -X POST https://api.example.com/api/tasks/reminders > /dev/null")}
''')

page("phpunit.html", f'''
{h2("1-install", "1. Instalirajte PHPUnit")}
{code("bash", "composer require --dev phpunit/phpunit")}
<p>Instaliramo ga kao razvojnu zavisnost, jer aplikaciji nije potreban za rad, a build za server ga izostavlja.</p>
{h2("2-configure", "2. Podesite ga")}
<p>{c("phpunit.xml")} u korenu projekta govori PHPUnitu gde su testovi:</p>
{code("xml", src("phpunit.xml"), "phpunit.xml")}
{h2("3-write", "3. Napišite test")}
<p>Test klasa se zove kao klasa koju testira, plus {c("Test")}: testovi za {c("TokenUtility")} su u {c("TokenUtilityTest")}. Svaka test metoda počinje sa {c("test")} i proverava jednu stvar pomoću tvrdnje (assertion):</p>
{code("php", '''<?php
namespace Unit;

use PHPUnit\\Framework\\TestCase;
use Utilities\\TokenUtility;

class TokenUtilityTest extends TestCase
{
    public function testGenerateToken(): void
    {
        $tokenUtility = new TokenUtility();

        $token = $tokenUtility->GenerateBasicToken(16);

        $this->assertIsString($token);
        $this->assertEquals(32, strlen($token));
    }
}''', "tests/Unit/TokenUtilityTest.php")}
<p>16 nasumičnih bajtova zapisanih heksadecimalno daju string od 32 znaka, i upravo to proveravamo.</p>
{h2("4-run", "4. Pokrenite testove")}
{code("bash", "vendor/bin/phpunit\nvendor/bin/phpunit --filter testGenerateToken\ndocker compose exec php vendor/bin/phpunit")}
{code("text", '''PHPUnit 11.5.2 by Sebastian Bergmann and contributors.

Runtime:       PHP 8.2.36
Configuration: /var/www/html/phpunit.xml

..                                                  2 / 2 (100%)

Time: 00:00.338, Memory: 8.00 MB

OK (2 tests, 10 assertions)''', "Izlaz")}
{note("Repozitorijumi razgovaraju sa pravom bazom i za sada nisu pokriveni testovima. Dobar sledeći korak je testiranje servisa sa lažnim repozitorijumom.", "tip")}
{h2("references", "Izvori")}
<p><a href="https://phptherightway.com/#testing">PHP The Right Way: testiranje</a> i <a href="https://docs.phpunit.de/en/11.5/">dokumentacija za PHPUnit 11</a>.</p>
''')

page("build-script.html", f'''
<p>Prođimo kroz {c("bin/build.sh")} od prvog do poslednjeg reda i pogledajmo zašto je svaki red tu. Na kraju ćete moći da napišete ovakvu build skriptu za bilo koji PHP projekat.</p>
{pipe([("box","Pokretanje tajmera","date +%s"),("cog","Učitavanje vrednosti","build-vars.sh"),("file","Kopiranje fajlova","u build/"),("composer","Instalacija paketa","bez razvojnih"),("table","Izmena .env","pomoću sed"),("check","Gotovo","ispis vremena")])}
{h2("1-skeleton", "1. Kostur")}
<p>Svaka Bash skripta počinje <i>shebangom</i>: redom koji sistemu kaže koji program izvršava fajl. Celu skriptu obavijamo i tajmerom, da bismo videli koliko build traje:</p>
{code("bash", SKELETON)}
<p>{c("date +%s")} ispisuje trenutno vreme u sekundama, a {c("$(...)")} čuva izlaz komande u promenljivu. {c("$((end-start))")} je aritmetika u Bashu: razlika je trajanje builda.</p>
{h2("2-load-values", "2. Učitavanje produkcijskih vrednosti")}
{code("bash", 'source "$(dirname "$0")/build-vars.sh"')}
<p>{c("source")} izvršava drugi fajl unutar trenutne skripte, pa svaka promenljiva definisana u {c("build-vars.sh")} postaje dostupna i ovde. {c("$0")} je putanja same skripte, a {c("dirname")} odseca ime fajla, pa ovaj red pronalazi {c("build-vars.sh")} odmah pored {c("build.sh")}.</p>
<p>{c("build-vars.sh")} je običan spisak parova: ime promenljive u {c(".env")} i vrednost koju ona treba da ima na serveru.</p>
{code("bash", BUILD_VARS, "bin/example.build-vars.sh")}
{note(f"{c('build-vars.sh')} sadrži produkcijske lozinke, pa je naveden u {c('.gitignore')}. U Git ide samo primer.", "warn")}
{h2("3-destination", "3. Pravljenje odredišnog foldera")}
{code("bash", DEST)}
<p>Build ide u {c("build/")} u korenu projekta. Skripta je u {c("bin/")}, pa se {c("cd ../")} prvo penje do korena. Zato je i morate pokrenuti iz foldera {c("bin/")}. {c("mkdir -p")} pravi folder i ne buni se ako on već postoji.</p>
{h2("4-copy", "4. Kopiranje onoga što serveru treba")}
{code("bash", 'cp -rpv app public src templates .env .htaccess composer.json composer.lock firebase.json "$DEST_DIR/"')}
<p>Opcije: {c("-r")} kopira foldere sa svim sadržajem, {c("-p")} čuva dozvole i datume fajlova, a {c("-v")} ispisuje svaki fajl dok ga kopira, pa možete da pratite šta se dešava.</p>
<div class="tbl"><table>
<thead><tr><th>Kopira se</th><th>Izostavlja se</th></tr></thead>
<tbody><tr>
<td>{c("app")} {c("public")} {c("src")} {c("templates")}: aplikacija<br>{c(".env")} {c("firebase.json")}: podešavanja i ključevi<br>{c(".htaccess")}: Apache preusmeravanja<br>{c("composer.json")} {c("composer.lock")}: spisak paketa</td>
<td>{c("vendor")}: instalira se iznova u sledećem koraku<br>{c("tests")} {c("phpunit.xml")}: trebaju samo tokom razvoja<br>{c("docker")} {c("compose.yaml")} {c("compose.dev.yaml")} {c("Dockerfile")}: Docker stekovi<br>{c("bin")} {c("docs")} {c(".git")}: alati i istorija</td>
</tr></tbody></table></div>
{h2("5-composer", "5. Instalacija produkcijskih paketa")}
{code("bash", COMPOSER)}
<p>{c("|| exit")} zaustavlja skriptu ako u folder ne može da se uđe, pa se paketi nikad ne instaliraju na pogrešno mesto. Zatim Composer instalira tačno one verzije koje su u {c("composer.lock")}:</p>
<div class="tbl"><table><tbody>
<tr><td>{c("--no-dev")}</td><td>preskače razvojne pakete kao što je PHPUnit</td></tr>
<tr><td>{c("--prefer-dist")}</td><td>preuzima arhive izdanja umesto da klonira Git repozitorijume, što je brže</td></tr>
<tr><td>{c("--no-interaction")} {c("--no-progress")}</td><td>nikad ne staje da nešto pita i drži izlaz kratkim</td></tr>
<tr><td>{c("--optimize-autoloader")}</td><td>pravi mapu svih klasa, pa PHP pronalazi klase bez pretraživanja foldera</td></tr>
</tbody></table></div>
{h2("6-rewrite-env", "6. Izmena .env fajla")}
<p>Iskopirani {c(".env")} i dalje ima vaše lokalne vrednosti. Po jedna {c("sed")} komanda za svako podešavanje menja ih produkcijskim. Evo prve:</p>
{code("bash", SED_LINE)}
<p>Izgleda strašno, pa hajde da je rastavimo:</p>
<ol class="steps">
<li>{c("sed -i")} menja {c("./.env")} na licu mesta, umesto da rezultat ispiše.</li>
<li>{c("s/OLD/NEW/")} je pretraga i zamena.</li>
<li>{c("^${ENV_DB_USER}=.*")} pronalazi red koji počinje sa {c("DB_USER=")} i hvata ostatak reda, kakva god da je bila stara vrednost.</li>
<li>{c("${ENV_DB_USER}='...'")} ponovo ispisuje red, sa novom vrednošću pod navodnicima.</li>
<li>Unutrašnji {c(INNER)} stavlja obrnutu kosu crtu ispred svakog {c("/")} i {c("&")} u novoj vrednosti. Oba znaka imaju posebno značenje za {c("sed")}, a URL-ovi su puni kosih crta.</li>
</ol>
<p>Isti red se ponavlja za lozinku baze, oba URL-a i putanju za skladište.</p>
{h2("full-script", "Cela skripta")}
{code("bash", BUILD_SH, "bin/build.sh")}
{h2("running-it", "Pokretanje")}
{code("bash", "cd bin" + chr(10) + "./build.sh")}
<p>Na Windowsu je pokrenite iz Git Basha ili WSL-a. Na macOS-u ugrađeni {c("sed")} traži {c("-i ''")} umesto {c("-i")}. Git ignoriše folder {c("build/")} i možete ga obrisati kad god hoćete; sledeći build ga pravi ponovo.</p>
''')

LINKS_SR = [("php","PHP priručnik","https://www.php.net/manual/en/"),("slim","Slim 4","https://www.slimframework.com/docs/v4/"),("composer","Composer","https://getcomposer.org/doc/"),
            ("docker","Docker Compose","https://docs.docker.com/compose/"),("nginx","nginx","https://nginx.org/en/docs/"),("mariadb","MariaDB","https://mariadb.com/kb/en/documentation/"),
            ("openapiinitiative","swagger-php","https://zircote.github.io/swagger-php/"),("swagger","Swagger UI","https://swagger.io/tools/swagger-ui/"),("jsonwebtokens","php-jwt","https://github.com/firebase/php-jwt"),
            ("firebase","Firebase PHP","https://firebase-php.readthedocs.io/"),("php","Izuzeci u PHP-u","https://www.php.net/manual/en/language.exceptions.php"),("github","Slim skeleton","https://github.com/slimphp/Slim-Skeleton")]
page("read-more.html", f'''
<p>Zvanična dokumentacija paketa i alata koji se koriste u ovom projektu. Sve je na engleskom.</p>
<ul class="links">{"".join(f'<li><a href="{u}">{logo(l)}<span>{n}</span></a></li>' for l, n, u in LINKS_SR)}</ul>
''')
