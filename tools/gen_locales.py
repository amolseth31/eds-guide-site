# Localised pages: German (de) and Simplified Chinese (zh). Executed by gen_content.py.
# English stays at the site root; each other language lives in its own folder.
LOC_META = {'de': 'Deutsch', 'zh': '中文'}
TRANSLATED = ['index', 'guides', 'faq', 'glossary', 'official-docs', 'embitel', 'integrate-mcp-server']

def lpage(loc, slug, title, desc, tags, *sections, guide=None):
    extra = {'translations': 'en, de, zh'} if slug in TRANSLATED else {}
    if guide:
        extra.update({'template': 'guide', 'category': guide[0], 'order': str(guide[1]), 'image': f'/images/thumbs/{slug}.jpg'})
    doc = '<body><header></header><main>' + ''.join(sections) + sec(meta(title, desc, tags, extra)) + '</main><footer></footer></body>'
    path = os.path.join(OUT, loc, slug + '.html')
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'w').write(doc)

def lcard(title, text, link, cta):
    return [f'<p><strong>{title}</strong></p><p>{text}</p><p><a href="{link}">{cta}</a></p>']

def home_car(rows):
    out = []
    for kind, media, poster, title, text, link, cta in rows:
        if kind == 'v':
            out.append([f'<a href="{media}">{media}</a>', poster, title, text, f'<a href="{link}">{cta}</a>'])
        else:
            out.append([media, title, text, f'<a href="{link}">{cta}</a>'])
    return blk('carousel autoplay promo hero', out)

# ---------------------------------------------------------------- German
DE_CAR = home_car([
    ('v', '/videos/gradient-flow.mp4', '/images/carousel/gradient-flow-poster.jpg', 'Neu: Einen Block erstellen, Schritt für Schritt', 'Alle Schritte zum Bau eines Edge-Delivery-Services-Blocks, mit einem funktionierenden Bild- und Video-Karussell.', '/create-a-block', 'Anleitung lesen (EN)'),
    ('i', '/images/carousel/city-night.jpg', '', 'Ihre EDS-Website von A bis Z einrichten', 'Repository, Cloud Manager, Webhook, da.live und die erste Synchronisierung, Schritt für Schritt.', '/setup', 'Einrichtung starten (EN)'),
    ('v', '/videos/network-pulse.mp4', '/images/carousel/network-pulse-poster.jpg', 'da.live professionell konfigurieren', 'Block-Bibliothek, Berechtigungen und Konfigurationstabellen, mit Generatoren, die die Zeilen für Sie schreiben.', '/dalive-config', 'Anleitung öffnen (EN)'),
    ('i', '/images/carousel/aurora.jpg', '', 'Mit fertigem Code starten', 'Eigenes Repository, keine Template-Synchronisierung. Holen Sie sich den Starter-Code in wenigen Minuten.', '/starter-code', 'Starter-Code holen (EN)'),
    ('v', '/videos/light-streaks.mp4', '/images/carousel/light-streaks-poster.jpg', 'Alle offiziellen Dokumente an einem Ort', 'Durchsuchen und filtern Sie die aem.live-Dokumentation, auf der diese Anleitungen aufbauen.', '/de/official-docs', 'Zum Doku-Hub'),
    ('i', '/images/carousel/ocean-sunset.jpg', '', 'Zusammenarbeit mit Embitel', 'Sie brauchen eine schnelle, gut pflegbare Edge-Delivery-Services-Website? Sprechen Sie mit unserem Team.', '/embitel', 'Kontakt aufnehmen (EN)'),
])

lpage('de', 'index', 'Edge Delivery Services mit da.live: Die praktischen Anleitungen',
      'Schritt-für-Schritt-Anleitungen zum Aufbau einer AEM-Edge-Delivery-Services-Website mit da.live.', 'eds, da.live, anleitungen',
  sec(DE_CAR),
  sec('<h1>Bauen Sie eine Edge-Delivery-Services-Website mit da.live</h1><p>Klare Schritt-für-Schritt-Anleitungen mit Screenshots und kopierfertigen Befehlen: einrichten, aufbauen, durchsuchen, lokalisieren und eine schnelle AEM-Edge-Delivery-Services-Website pflegen.</p><p><strong><a href="/de/guides">Alle Anleitungen ansehen</a></strong></p><p><em><a href="/starter-code">Starter-Code holen</a></em></p><ul><li><strong>15</strong> Schritt-für-Schritt-Anleitungen</li><li><strong>90+</strong> Screenshots</li><li><strong>Kopierfertige</strong> Codes und Befehle</li></ul>', style='hero'),
  sec(note('<strong>Hinweis zur Sprache:</strong> Diese Seiten sind ein Beispiel für eine mehrsprachige EDS-Website. Startseite, Anleitungsübersicht, FAQ, Glossar und der Doku-Hub sind übersetzt. Die ausführlichen Anleitungen sind noch auf Englisch und mit (EN) oder „Nur auf Englisch“ gekennzeichnet. Wie diese Website aufgebaut ist, steht in der <a href="/translate-site">Anleitung zur Übersetzung</a>.', 'tip')),
  sec('<h2>Warum diese Anleitungen</h2><p>Edge Delivery Services verändert, wie AEM-Websites entstehen. Seiten werden wie Dokumente geschrieben, der Code liegt in Ihrem eigenen Repository und die Seiten sind von Haus aus schnell. Die offizielle Dokumentation ist vollständig, aber über viele Stellen verteilt. Diese Anleitungen bringen die ganze Reise in eine Reihenfolge: vom leeren Repository bis zur live geschalteten, mehrsprachigen, durchsuchbaren Website.</p>',
      blk('columns', [['<p><strong>Schritt für Schritt</strong></p><p>Jede Anleitung ist eine nummerierte Schrittfolge. Jeder Schritt sagt, was Sie anklicken, was Sie eingeben und was Sie sehen sollten.</p>', '<p><strong>Echte Screenshots</strong></p><p>Rund 90 Screenshots zeigen die Oberflächen von da.live, Cloud Manager und den Admin-Werkzeugen.</p>', '<p><strong>Kopieren und ausführen</strong></p><p>Code und Befehle haben eine Kopieren-Schaltfläche. Die Beispiele verwenden Platzhalternamen und sind an kein Unternehmen gebunden.</p>']])),
  sec('<h2>Ein Lernpfad</h2>', steps(['<strong>Den Code besitzen.</strong> Starten Sie mit der <a href="/starter-code">fertigen Code-Basis</a> in Ihrem eigenen Repository.', '<strong>Verbinden und einrichten.</strong> Verknüpfen Sie Repository, Cloud Manager und da.live in der <a href="/setup">Einrichtungsanleitung</a>.', '<strong>Die Website bauen.</strong> Seiten, Blöcke, Vorlagen und Navigation in <a href="/build-your-site">Website aufbauen</a>. Sie kommen vom klassischen AEM? Lesen Sie <a href="/migrate-to-eds">Migration zu EDS</a>.', '<strong>Funktionen ergänzen.</strong> <a href="/metadata">Metadaten</a>, <a href="/search">Suche</a>, <a href="/assets">AEM Assets</a>, <a href="/content-fragments">Content Fragments</a> und <a href="/translate-site">Sprachen</a>.', '<strong>Sauber halten.</strong> Nutzen Sie die <a href="/admin-tools">Admin-Werkzeuge</a> und die <a href="/stale-page-check-utility">Prüfung veralteter Seiten</a>.']), style='highlight'),
  sec(blk('blog-slider', [['Neu im Blog']])),
  sec('<h2>Was möchtest du tun?</h2><p>Beschreibe dein Ziel und erhalte die drei passendsten Anleitungen, oder frage den Assistenten.</p>', blk('ai-finder', [['']])),
  sec('<h2>So hilft dir der KI-Assistent</h2><p>Nutze den Button <strong>KI fragen</strong> unten rechts auf jeder Seite. Er antwortet nur aus diesen Anleitungen, und mit „Dunkelmodus“ wechselst du das Design.</p>', blk('cards', [['<p><strong>Findet schnell die richtige Anleitung</strong></p><p>Beschreibe dein Ziel in eigenen Worten. Der Finder wählt die drei besten Anleitungen, du musst keine Seitennamen kennen.</p>'], ['<p><strong>Antworten aus den Anleitungen, mit Quellen</strong></p><p>Stelle eine Frage und erhalte die passende Textstelle, den Befehl oder Schritt samt Link zur Seite. Nichts wird erfunden, du kannst jede Antwort prüfen.</p>'], ['<p><strong>Fasst jede Anleitung zusammen</strong></p><p>Auf einer Anleitungsseite genügt ein Klick für eine Kurzfassung und die Lesezeit.</p>'], ['<p><strong>Kostenlos und privat</strong></p><p>Läuft im Browser mit den Inhalten dieser Seite. Kein Konto, kein API-Schlüssel, keine Daten an einen KI-Dienst.</p>']])),
  sec('<h2>Neueste Anleitungen</h2>', blk('blog-list', [['limit', '6'], ['filters', 'no']]), '<p><a href="/de/guides">Alle Anleitungen ansehen</a></p>'),
  sec('<h2>Für wen das gedacht ist</h2>', blk('columns', [['<p><strong>Entwickler</strong></p><p>Repository einrichten, Blöcke schreiben, Cloud Manager verbinden und Code verwalten.</p><p><a href="/starter-code">Starter-Code</a> · <a href="/setup">Einrichtung</a></p>', '<p><strong>Autoren</strong></p><p>Seiten schreiben, Blöcke und Metadaten nutzen und sicher veröffentlichen.</p><p><a href="/build-your-site">Website aufbauen</a> · <a href="/metadata">Metadaten</a></p>', '<p><strong>Website-Verantwortliche</strong></p><p>Eine Migration planen, Sprachen ausrollen und die Website frei von veralteten Seiten halten.</p><p><a href="/migrate-to-eds">Migration</a> · <a href="/locales">Locales</a></p>']])),
  sec('<h2>So greift alles ineinander</h2>', ul(['<strong>Autoren</strong> schreiben Seiten in da.live. Der Seitenpfad ist die URL.', '<strong>Entwickler</strong> besitzen den Code in einem Git-Repository. Es gibt keinen Build-Schritt.', '<strong>Cloud Manager</strong> verknüpft das Repository mit der Website, sodass ein Push auf <code>main</code> den Code live schaltet.', '<strong>Die Vorschau</strong> liegt auf <code>.aem.page</code>, live ist <code>.aem.live</code>. Prüfen Sie zuerst in der Vorschau.'])),
  sec('<h2>Kurze Antworten</h2>', faq([['Gibt es einen Build-Schritt?', '<p>Nein. Was in Ihrem Repository liegt, läuft.</p>'], ['Muss ich mit dem Repository von Adobe synchronisieren?', '<p>Nein. Kopieren Sie den Starter-Code einmal in Ihr eigenes Repository. Siehe <a href="/starter-code">Starter-Code</a>.</p>'], ['Wo finde ich alle Fragen?', '<p>Auf der Seite <a href="/de/faq">FAQ</a>. Begriffe erklärt das <a href="/de/glossary">Glossar</a>.</p>']])))

lpage('de', 'guides', 'Alle Anleitungen', 'Alle Edge-Delivery-Services-Anleitungen mit Suche und Filtern.', 'eds, anleitungen',
  sec('<h1>Alle Anleitungen</h1><p>Nach Thema filtern oder per Stichwort suchen. Anleitungen mit dem Hinweis „Nur auf Englisch“ sind noch nicht übersetzt und öffnen die englische Seite.</p>', blk('blog-list', [['limit', '100']])))

DE_FAQ = [
 ('Erste Schritte', [
  ['Was ist Edge Delivery Services?', '<p>Edge Delivery Services (EDS) ist der AEM-Weg, Websites direkt vom Edge mit sehr schnellen Seiten auszuliefern. Der Inhalt kommt aus Dokumenten, der Code aus einem Git-Repository, und dazwischen gibt es keinen Build-Schritt.</p>'],
  ['Was ist da.live?', '<p>da.live ist ein browserbasiertes Authoring-Werkzeug für Edge Delivery. Sie schreiben Seiten wie Dokumente, fügen Blöcke aus der Bibliothek ein und prüfen und veröffentlichen am selben Ort.</p>'],
  ['Brauche ich AEM, um Edge Delivery zu nutzen?', '<p>Für die Grundlagen nicht. Sie brauchen ein Code-Repository, eine Inhaltsquelle wie da.live und die Edge-Delivery-Dienste. AEM kommt ins Spiel, wenn Sie AEM Assets oder Content Fragments nutzen oder das Repository über Cloud Manager verwalten.</p>'],
  ['Wo fange ich an?', '<p>Folgen Sie dem Lernpfad auf der <a href="/de/">Startseite</a>: <a href="/starter-code">Starter-Code</a>, <a href="/setup">Einrichtung</a>, dann <a href="/build-your-site">Website aufbauen</a>.</p>']]),
 ('Code und Repositories', [
  ['Gibt es einen Build-Schritt?', '<p>Nein. Was in Ihrem Repository liegt, läuft. Committen Sie die gebauten Dateien, wenn Sie einen Bundler verwenden.</p>'],
  ['Muss ich mit einem Template-Repository synchronisieren?', '<p>Nein. Erstellen Sie Ihr Repository einmal aus dem AEM-Boilerplate, danach ist es unabhängig. Siehe <a href="/starter-code">Starter-Code</a>.</p>'],
  ['Warum muss der Repository-Name kurz sein?', '<p>Repository-, Site- und Branch-Name werden Teile der Vorschauadresse. Jeder Teil einer Adresse ist auf 63 Zeichen begrenzt.</p>'],
  ['Welche Git-Anbieter funktionieren mit Bring Your Own Git?', '<p>Die Dokumentation von Adobe nennt GitHub Enterprise, Bitbucket, GitLab und Azure DevOps. Ein privates github.com-Repository lässt sich ebenfalls in Cloud Manager hinzufügen. Die <a href="/setup">Einrichtungsanleitung</a> zeigt den ganzen Ablauf.</p>'],
  ['Darf ich scripts/aem.js bearbeiten?', '<p>Nein. Das ist die Kernbibliothek. Eigenen Code legen Sie in <code>scripts.js</code>, <code>delayed.js</code> oder in eigenen Block-Dateien ab.</p>']]),
 ('Authoring und Veröffentlichen', [
  ['Was ist der Unterschied zwischen .aem.page und .aem.live?', '<p>Vorschau und Live. Prüfen Sie Änderungen auf <code>.aem.page</code> und veröffentlichen Sie dann auf <code>.aem.live</code>.</p>'],
  ['Wie füge ich einer Seite einen Block hinzu?', '<p>Fügen Sie im da.live-Editor eine Tabelle ein und tragen Sie den Blocknamen in die erste Zeile ein, oder wählen Sie den Block in der Bibliothek. Siehe <a href="/build-your-site">Website aufbauen</a>.</p>'],
  ['Wo lege ich Seitentitel und Beschreibung fest?', '<p>In einem Metadata-Block am Seitenende, mit website-weiten Standardwerten im <code>metadata</code>-Sheet. Siehe <a href="/metadata">Metadaten</a>.</p>'],
  ['Ich habe eine Seite gelöscht, aber sie ist noch live.', '<p>Das Löschen eines Quelldokuments hebt die Veröffentlichung nicht auf. Siehe <a href="/stale-pages">veraltete Seiten</a> und das <a href="/stale-page-check-utility">Prüfwerkzeug</a>.</p>'],
  ['Mein Menü oder Footer ist leer.', '<p>Veröffentlichen Sie die Dokumente <code>nav</code> und <code>footer</code>. Seiten laden sie von diesen Pfaden. Bei mehrsprachigen Websites braucht jede Sprache ihre eigenen, zum Beispiel <code>/de/nav</code> und <code>/de/footer</code>.</p>']]),
 ('Suche, Sprachen und Inhalte', [
  ['Warum erscheint meine Seite nicht in der Suche?', '<p>Prüfen Sie die Ein- und Ausschlüsse in <code>helix-query.yaml</code> und veröffentlichen Sie die Seite erneut. Siehe <a href="/search">Suche</a>.</p>'],
  ['Wie erstelle ich eine Version der Website in einer anderen Sprache?', '<p>Eine Sprache ist ein Ordner, zum Beispiel <code>/de</code> oder <code>/zh</code>. Siehe <a href="/translate-site">Website übersetzen</a> und <a href="/locales">Locales ausrollen</a>.</p>'],
  ['Können Autoren Bilder aus AEM Assets auswählen?', '<p>Ja, mit AEM Assets as a Cloud Service, verbunden mit da.live. Siehe <a href="/assets">AEM Assets</a>.</p>'],
  ['Kann ich strukturierte Inhalte wiederverwenden?', '<p>Ja. AEM Content Fragments können Blöcke über einen Delivery-Endpunkt speisen. Siehe <a href="/content-fragments">Content Fragments</a>.</p>'],
  ['Wo finde ich Massen-Vorschau und -Veröffentlichung?', '<p>In den Admin-Werkzeugen auf tools.aem.live. Siehe <a href="/admin-tools">Admin-Werkzeuge</a>.</p>']]),
 ('Fehler und Zugriff', [
  ['Ich bekomme ein 401 von der Admin-API.', '<p>Das Token ist abgelaufen oder gehört zum falschen Konto. Melden Sie sich erneut an und kopieren Sie ein frisches Token. Tokens laufen nach etwa einer Stunde ab.</p>'],
  ['Der Konfigurationsaufruf liefert 404.', '<p>Die Website existiert im Konfigurationsdienst noch nicht. Legen Sie sie zuerst an und verknüpfen Sie dann den Code. Siehe <a href="/setup">Einrichtung</a>.</p>'],
  ['Die Live-URL zeigt 404.', '<p>Unter diesem Pfad ist nichts veröffentlicht. Zeigen Sie eine Seite in der Vorschau an und veröffentlichen Sie sie. Die Stammadresse braucht die veröffentlichte Seite <code>index</code>.</p>'],
  ['Die Stile werden nicht geladen.', '<p>Prüfen Sie, ob <code>head.html</code> das Stylesheet einbindet und die Code-Synchronisierung abgeschlossen ist. Öffnen Sie <code>/styles/styles.css</code> auf der Vorschauadresse.</p>']]),
]
lpage('de', 'faq', 'EDS und da.live: Häufige Fragen', 'Kurze Antworten auf häufige Fragen zu Edge-Delivery-Services-Projekten mit da.live.', 'eds, faq, häufige fragen',
  sec('<h1>Häufig gestellte Fragen</h1><p>Kurze Antworten mit Links zu den ausführlichen Anleitungen. Öffnen Sie eine Frage, um die Antwort zu lesen.</p>'),
  *[sec(f'<h2>{g}</h2>', faq(qs)) for g, qs in DE_FAQ])

lpage('de', 'glossary', 'Glossar', 'Verständliche Definitionen der Begriffe in den Edge-Delivery-Services-Anleitungen.', 'eds, glossar, begriffe',
  sec('<h1>Glossar</h1><p>Die Begriffe aus den Anleitungen, in einfacher Sprache.</p>'),
  sec('<h2>Plattform</h2>', faq([
    ['Edge Delivery Services (EDS)', '<p>Der AEM-Weg, Websites vom Edge auszuliefern. Seiten entstehen aus Dokumenten und einem Code-Repository, ohne Build-Schritt.</p>'],
    ['da.live', '<p>Das browserbasierte Authoring-Werkzeug für Edge Delivery. Inhalte werden als Dokumente und Tabellen gespeichert.</p>'],
    ['Cloud Manager', '<p>Das AEM-Werkzeug für Repositories, Programme und Pipelines. In diesen Anleitungen verknüpft es Ihr Repository mit Edge Delivery.</p>'],
    ['Bring Your Own Git (BYO Git)', '<p>Ein Setup, in dem Ihr eigenes Git-Repository die Codequelle für Edge Delivery ist, verknüpft über Cloud Manager.</p>'],
    ['AEM Code Sync', '<p>Eine GitHub-App, die ein github.com-Repository mit Edge Delivery synchronisiert. Sie ist die Alternative zu Bring Your Own Git und legt die Organisation für den ersten Admin an.</p>'],
    ['Konfigurationsdienst', '<p>Der Dienst hinter <code>admin.hlx.page/config</code>, in dem Organisations- und Website-Einstellungen liegen.</p>']])),
  sec('<h2>Inhalt</h2>', faq([
    ['Block', '<p>Ein wiederverwendbarer Teil einer Seite, als Tabelle verfasst und durch JavaScript und CSS im Ordner <code>blocks/</code> aufbereitet.</p>'],
    ['Abschnitt (Section)', '<p>Ein Teil einer Seite, der im Dokument durch eine horizontale Linie getrennt ist. Abschnitte können über einen Section-Metadata-Block einen Stil erhalten.</p>'],
    ['Standardinhalt (Default Content)', '<p>Überschriften, Absätze, Listen, Links und Bilder außerhalb von Blöcken.</p>'],
    ['Metadata-Block', '<p>Eine Tabelle am Ende einer Seite, die Titel, Beschreibung, Bild und weitere Eigenschaften festlegt. Siehe <a href="/metadata">Metadaten</a>.</p>'],
    ['Fragment', '<p>Eine Seite, deren Inhalt in andere Seiten eingebunden wird, etwa Navigation und Footer.</p>'],
    ['Content Fragment', '<p>Strukturierter Inhalt, der in AEM as a Cloud Service verfasst und als JSON ausgeliefert wird. Siehe <a href="/content-fragments">Content Fragments</a>.</p>']])),
  sec('<h2>Auslieferung</h2>', faq([
    ['Vorschau (.aem.page)', '<p>Die Adresse, unter der Sie eine Seite prüfen, bevor sie live geht.</p>'],
    ['Live (.aem.live)', '<p>Die veröffentlichte Adresse, die Besucher über das CDN erreichen.</p>'],
    ['Query-Index', '<p>Eine JSON-Liste der veröffentlichten Seiten, erzeugt aus <code>helix-query.yaml</code>. Such- und Listenblöcke lesen sie. Siehe <a href="/search">Suche</a>.</p>'],
    ['Sidekick', '<p>Die Browser-Erweiterung für Vorschau, Veröffentlichung und weitere Seitenaktionen.</p>'],
    ['hreflang', '<p>Ein Tag, das Suchmaschinen sagt, welche Sprachversion einer Seite sie anzeigen sollen. Siehe <a href="/translate-site">Website übersetzen</a>.</p>'],
    ['Locale', '<p>Eine Sprachversion der Website, hier ein Ordner wie <code>/de</code> oder <code>/zh</code> mit eigener Navigation, eigenem Footer und eigenem Query-Index.</p>'],
    ['Veraltete Seite', '<p>Eine Seite, die noch live ist, obwohl ihr Quelldokument gelöscht wurde. Siehe <a href="/stale-pages">veraltete Seiten</a>.</p>']])))

DE_NAV = ('<body><header></header><main><div><p>Edge Delivery Services Guide</p></div><div><ul>'
  '<li><a href="/de/guides">Anleitungen</a><ul>'
  '<li><a href="/setup">Einrichtung</a></li><li><a href="/starter-code">Starter-Code</a></li><li><a href="/add-site-to-cloud-manager">Website zu Cloud Manager</a></li><li><a href="/migrate-to-eds">Migration von AEM</a></li><li><a href="/build-your-site">Website aufbauen</a></li>'
  '<li><a href="/create-a-block">Block erstellen</a></li><li><a href="/dalive-config">da.live-Konfiguration</a></li><li><a href="/de/official-docs">Offizielle Doku</a></li>'
  '<li><a href="/metadata">Metadaten</a></li><li><a href="/assets">AEM Assets</a></li><li><a href="/content-fragments">Content Fragments</a></li><li><a href="/search">Suche</a></li>'
  '<li><a href="/locales">Locales</a></li><li><a href="/translate-site">Übersetzen</a></li><li><a href="/stale-pages">Veraltete Seiten</a></li><li><a href="/stale-page-check-utility">Prüfung veralteter Seiten</a></li>'
  '<li><a href="/integrate-mcp-server">KI-MCP-Integration</a></li><li><a href="/admin-tools">Admin-Werkzeuge</a></li></ul></li>'
  '<li><a href="/blogs">Blog</a></li><li><a href="/de/faq">FAQ</a></li><li><a href="/de/glossary">Glossar</a></li><li><a href="/embitel">Mit Embitel arbeiten</a></li></ul></div>'
  '<div><p><strong><a href="/starter-code">Starter-Code holen</a></strong></p></div></main><footer></footer></body>')
DE_FOOTER = ('<body><header></header><main>'
  '<div><p><strong>Edge Delivery Services Guide</strong></p><p>Klare Schritt-für-Schritt-Anleitungen zum Bauen, Lokalisieren und Pflegen einer schnellen AEM-Edge-Delivery-Services-Website mit da.live.</p></div>'
  '<div><p><strong>Anleitungen</strong></p><ul><li><a href="/setup">Einrichtung</a></li><li><a href="/starter-code">Starter-Code</a></li><li><a href="/build-your-site">Website aufbauen</a></li><li><a href="/migrate-to-eds">Migration von AEM</a></li><li><a href="/search">Suche</a></li></ul></div>'
  '<div><p><strong>Ressourcen</strong></p><ul><li><a href="/de/guides">Alle Anleitungen</a></li><li><a href="/de/faq">FAQ</a></li><li><a href="/de/glossary">Glossar</a></li><li><a href="/de/official-docs">Offizielle Doku</a></li><li><a href="https://www.aem.live/docs/">Offizielle Dokumentation (aem.live)</a></li></ul></div>'
  '<div><p>Präsentiert von <strong style="display:inline"><a href="/embitel">Embitel Technologies</a></strong> · <a href="/embitel">Bauen Sie Ihre Edge-Delivery-Services-Website mit uns</a>. Beispielanleitungen für Edge Delivery Services mit da.live. Alle Namen in den Beispielen sind Platzhalter.</p></div>'
  '</main><footer></footer></body>')

# ---------------------------------------------------------------- Chinese (Simplified)
ZH_CAR = home_car([
    ('v', '/videos/gradient-flow.mp4', '/images/carousel/gradient-flow-poster.jpg', '新指南：一步步创建区块', '创建 Edge Delivery Services 区块的完整步骤，附带可运行的图片与视频轮播示例。', '/create-a-block', '阅读指南（英文）'),
    ('i', '/images/carousel/city-night.jpg', '', '从头到尾搭建你的 EDS 网站', '代码仓库、Cloud Manager、Webhook、da.live 以及首次同步，一步一步完成。', '/setup', '开始设置（英文）'),
    ('v', '/videos/network-pulse.mp4', '/images/carousel/network-pulse-poster.jpg', '专业配置 da.live', '区块库、权限和配置表，还有能自动生成表格行的生成器。', '/dalive-config', '打开指南（英文）'),
    ('i', '/images/carousel/aurora.jpg', '', '从现成代码开始', '拥有自己的代码仓库，无需同步模板。几分钟内获取起始代码。', '/starter-code', '获取起始代码（英文）'),
    ('v', '/videos/light-streaks.mp4', '/images/carousel/light-streaks-poster.jpg', '所有官方文档，一站查找', '搜索并筛选这些指南所依据的 aem.live 官方文档。', '/zh/official-docs', '前往文档中心'),
    ('i', '/images/carousel/ocean-sunset.jpg', '', '与 Embitel 合作', '需要一个快速、易于维护的 Edge Delivery Services 网站？欢迎联系我们的团队。', '/embitel', '联系我们（英文）'),
])

lpage('zh', 'index', '使用 da.live 构建 Edge Delivery Services 网站：实用指南',
      '分步指南，教你用 da.live 创建 AEM Edge Delivery Services 网站。', 'eds, da.live, 指南',
  sec(ZH_CAR),
  sec('<h1>使用 da.live 构建 Edge Delivery Services 网站</h1><p>清晰的分步指南，配有截图和可直接复制的命令：设置、构建、搜索、多语言本地化，以及维护一个快速的 AEM Edge Delivery Services 网站。</p><p><strong><a href="/zh/guides">浏览全部指南</a></strong></p><p><em><a href="/starter-code">获取起始代码</a></em></p><ul><li><strong>15</strong> 篇分步指南</li><li><strong>90+</strong> 张截图</li><li><strong>可复制</strong>的代码和命令</li></ul>', style='hero'),
  sec(note('<strong>语言说明：</strong>本页面是多语言 EDS 网站的示例。首页、指南列表、常见问题、术语表和文档中心已翻译。详细指南目前仍为英文，并标有“（英文）”或“仅英文”。这个网站是如何搭建的，请阅读<a href="/translate-site">翻译指南</a>。', 'tip')),
  sec('<h2>为什么需要这些指南</h2><p>Edge Delivery Services 改变了 AEM 网站的构建方式：页面像文档一样编写，代码存放在你自己的代码仓库中，页面天生就很快。官方文档很完整，但分散在许多地方。这些指南把整个过程按顺序串起来，从空仓库到上线的多语言、可搜索网站。</p>',
      blk('columns', [['<p><strong>一步一步</strong></p><p>每篇指南都是带编号的操作流程。每一步都会告诉你点击什么、输入什么，以及应该看到什么。</p>', '<p><strong>真实截图</strong></p><p>约 90 张截图展示你在 da.live、Cloud Manager 和管理工具中会看到的界面。</p>', '<p><strong>复制即用</strong></p><p>代码和命令都带有复制按钮。示例使用占位名称，不绑定任何公司。</p>']])),
  sec('<h2>学习路径</h2>', steps(['<strong>拥有自己的代码。</strong>从你自己仓库中的<a href="/starter-code">现成代码库</a>开始。', '<strong>连接并设置。</strong>在<a href="/setup">设置指南</a>中关联仓库、Cloud Manager 和 da.live。', '<strong>构建网站。</strong>在<a href="/build-your-site">构建你的网站</a>中学习页面、区块、模板和导航。来自传统 AEM？请阅读<a href="/migrate-to-eds">迁移到 EDS</a>。', '<strong>添加功能。</strong><a href="/metadata">元数据</a>、<a href="/search">搜索</a>、<a href="/assets">AEM Assets</a>、<a href="/content-fragments">内容片段</a>和<a href="/translate-site">多语言</a>。', '<strong>保持整洁。</strong>使用<a href="/admin-tools">管理工具</a>和<a href="/stale-page-check-utility">过期页面检查</a>。']), style='highlight'),
  sec(blk('blog-slider', [['博客最新文章']])),
  sec('<h2>你想做什么？</h2><p>描述你的目标，获取最合适的三篇指南，或直接询问助手。</p>', blk('ai-finder', [['']])),
  sec('<h2>AI 助手能帮你做什么</h2><p>点击每个页面右下角的<strong>问 AI</strong>按钮。它只根据这些指南回答，说“切换到深色模式”即可换主题。</p>', blk('cards', [['<p><strong>快速找到合适的指南</strong></p><p>用自己的话描述目标，指南查找器会挑出最合适的三篇，无需知道页面名称。</p>'], ['<p><strong>答案来自指南，并附来源</strong></p><p>提问后直接给出指南中的相关段落、命令或步骤，并附来源链接。不会编造内容，每条答案都可核对。</p>'], ['<p><strong>一键总结指南</strong></p><p>在指南页面点一下即可得到简短总结和阅读时间。</p>'], ['<p><strong>免费且私密</strong></p><p>在浏览器中基于本站内容运行。无需账号、无需 API 密钥，也不会把数据发送给 AI 服务。</p>']])),
  sec('<h2>最新指南</h2>', blk('blog-list', [['limit', '6'], ['filters', 'no']]), '<p><a href="/zh/guides">查看全部指南</a></p>'),
  sec('<h2>适合哪些人</h2>', blk('columns', [['<p><strong>开发者</strong></p><p>设置代码仓库、编写区块、连接 Cloud Manager 并管理代码。</p><p><a href="/starter-code">起始代码</a> · <a href="/setup">设置</a></p>', '<p><strong>内容作者</strong></p><p>编写页面，使用区块和元数据，放心发布。</p><p><a href="/build-your-site">构建你的网站</a> · <a href="/metadata">元数据</a></p>', '<p><strong>网站负责人</strong></p><p>规划迁移、推出多种语言，并保持网站没有过期页面。</p><p><a href="/migrate-to-eds">迁移</a> · <a href="/locales">区域设置</a></p>']])),
  sec('<h2>各部分如何配合</h2>', ul(['<strong>作者</strong>在 da.live 中编写页面，页面路径就是网址。', '<strong>开发者</strong>在 Git 仓库中维护代码，没有构建步骤。', '<strong>Cloud Manager</strong> 把仓库与网站关联起来，推送到 <code>main</code> 即可让代码上线。', '<strong>预览</strong>在 <code>.aem.page</code>，线上在 <code>.aem.live</code>。请先在预览环境检查。'])),
  sec('<h2>快速解答</h2>', faq([['有构建步骤吗？', '<p>没有。仓库里有什么，就运行什么。</p>'], ['需要与 Adobe 的仓库同步吗？', '<p>不需要。把起始代码一次性复制到你自己的仓库即可。参见<a href="/starter-code">起始代码</a>。</p>'], ['在哪里可以看到全部问题？', '<p>在<a href="/zh/faq">常见问题</a>页面。术语解释见<a href="/zh/glossary">术语表</a>。</p>']])))

lpage('zh', 'guides', '全部指南', '所有 Edge Delivery Services 指南，支持搜索和筛选。', 'eds, 指南',
  sec('<h1>全部指南</h1><p>按主题筛选或按关键词搜索。标有“仅英文”的指南尚未翻译，点击会打开英文页面。</p>', blk('blog-list', [['limit', '100']])))

ZH_FAQ = [
 ('入门', [
  ['什么是 Edge Delivery Services？', '<p>Edge Delivery Services（EDS）是 AEM 直接从边缘提供网站、让页面极速加载的方式。内容来自文档，代码来自 Git 仓库，两者之间没有构建步骤。</p>'],
  ['什么是 da.live？', '<p>da.live 是 Edge Delivery 的浏览器创作工具。你像写文档一样写页面，用区块库添加区块，并在同一个地方预览和发布。</p>'],
  ['使用 Edge Delivery 一定需要 AEM 吗？', '<p>基础用法不需要。你需要一个代码仓库、一个像 da.live 这样的内容源，以及 Edge Delivery 服务。使用 AEM Assets、内容片段，或通过 Cloud Manager 管理仓库时才会用到 AEM。</p>'],
  ['从哪里开始？', '<p>按照<a href="/zh/">首页</a>上的学习路径：<a href="/starter-code">起始代码</a>、<a href="/setup">设置</a>，然后<a href="/build-your-site">构建你的网站</a>。</p>']]),
 ('代码与仓库', [
  ['有构建步骤吗？', '<p>没有。仓库里有什么，就运行什么。如果使用打包工具，请提交构建后的输出。</p>'],
  ['必须与模板仓库同步吗？', '<p>不需要。从 AEM boilerplate 创建一次仓库，之后它就是独立的。参见<a href="/starter-code">起始代码</a>。</p>'],
  ['为什么仓库名称必须简短？', '<p>仓库、站点和分支名称会成为预览地址的一部分，地址的每一段限制为 63 个字符。</p>'],
  ['Bring Your Own Git 支持哪些 Git 提供商？', '<p>Adobe 文档列出了 GitHub Enterprise、Bitbucket、GitLab 和 Azure DevOps。也可以在 Cloud Manager 中添加私有的 github.com 仓库。完整流程见<a href="/setup">设置指南</a>。</p>'],
  ['可以修改 scripts/aem.js 吗？', '<p>不可以。它是核心库。请把自己的代码放在 <code>scripts.js</code>、<code>delayed.js</code> 或你自己的区块文件中。</p>']]),
 ('创作与发布', [
  ['.aem.page 和 .aem.live 有什么区别？', '<p>前者是预览，后者是线上。先在 <code>.aem.page</code> 检查更改，再发布到 <code>.aem.live</code>。</p>'],
  ['如何向页面添加区块？', '<p>在 da.live 编辑器中插入表格，在第一行输入区块名称，或者从区块库中选择区块。参见<a href="/build-your-site">构建你的网站</a>。</p>'],
  ['在哪里设置页面标题和描述？', '<p>在页面末尾的 Metadata 区块中设置，全站默认值放在 <code>metadata</code> 表格里。参见<a href="/metadata">元数据</a>。</p>'],
  ['我删除了页面，但它仍在线上。', '<p>删除源文档并不会取消发布。参见<a href="/stale-pages">过期页面</a>和<a href="/stale-page-check-utility">过期页面检查工具</a>。</p>'],
  ['我的菜单或页脚是空的。', '<p>请发布 <code>nav</code> 和 <code>footer</code> 文档，页面会从这些路径加载它们。多语言网站的每种语言都需要各自的文档，例如 <code>/zh/nav</code> 和 <code>/zh/footer</code>。</p>']]),
 ('搜索、语言与内容', [
  ['为什么我的页面不在搜索结果中？', '<p>检查 <code>helix-query.yaml</code> 的包含和排除规则，然后重新发布页面。参见<a href="/search">搜索</a>。</p>'],
  ['如何创建网站的另一种语言版本？', '<p>一种语言就是一个文件夹，例如 <code>/de</code> 或 <code>/zh</code>。参见<a href="/translate-site">翻译你的网站</a>和<a href="/locales">推出区域设置</a>。</p>'],
  ['作者可以从 AEM Assets 中选择图片吗？', '<p>可以，将 AEM Assets as a Cloud Service 与 da.live 连接即可。参见 <a href="/assets">AEM Assets</a>。</p>'],
  ['可以复用结构化内容吗？', '<p>可以。AEM 内容片段可以通过交付端点为区块提供数据。参见<a href="/content-fragments">内容片段</a>。</p>'],
  ['在哪里批量预览和发布？', '<p>在 tools.aem.live 的管理工具中。参见<a href="/admin-tools">管理工具</a>。</p>']]),
 ('错误与访问', [
  ['Admin API 返回 401。', '<p>令牌已过期或属于错误的账号。重新登录并复制新的令牌。令牌大约一小时后过期。</p>'],
  ['配置调用返回 404。', '<p>该站点还不存在于配置服务中。请先创建，再关联代码。参见<a href="/setup">设置</a>。</p>'],
  ['线上地址显示 404。', '<p>该路径下没有已发布的内容。请预览并发布页面。根地址需要发布 <code>index</code> 页面。</p>'],
  ['样式没有加载。', '<p>检查 <code>head.html</code> 是否链接了样式表，以及代码同步是否已完成。在预览地址上打开 <code>/styles/styles.css</code>。</p>']]),
]
lpage('zh', 'faq', 'EDS 与 da.live 常见问题', '关于用 da.live 创作的 Edge Delivery Services 项目的常见问题简明解答。', 'eds, faq, 常见问题',
  sec('<h1>常见问题</h1><p>简短的解答，并附有完整指南的链接。点击问题即可查看答案。</p>'),
  *[sec(f'<h2>{g}</h2>', faq(qs)) for g, qs in ZH_FAQ])

lpage('zh', 'glossary', '术语表', 'Edge Delivery Services 指南中所用术语的通俗解释。', 'eds, 术语表, 术语',
  sec('<h1>术语表</h1><p>指南中出现的术语，用通俗的话解释。</p>'),
  sec('<h2>平台</h2>', faq([
    ['Edge Delivery Services（EDS）', '<p>AEM 从边缘交付网站的方式。页面由文档和代码仓库构建，没有构建步骤。</p>'],
    ['da.live', '<p>Edge Delivery 的浏览器创作工具。内容以文档和表格的形式存储。</p>'],
    ['Cloud Manager', '<p>管理仓库、程序和流水线的 AEM 工具。在这些指南中，它把你的仓库关联到 Edge Delivery。</p>'],
    ['Bring Your Own Git（BYO Git）', '<p>一种设置：以你自己的 Git 仓库作为 Edge Delivery 的代码来源，通过 Cloud Manager 关联。</p>'],
    ['AEM Code Sync', '<p>把 github.com 仓库同步到 Edge Delivery 的 GitHub 应用。它是 Bring Your Own Git 的替代方案，并会为第一位管理员创建组织。</p>'],
    ['配置服务', '<p><code>admin.hlx.page/config</code> 背后的服务，组织和站点设置都存放在这里。</p>']])),
  sec('<h2>内容</h2>', faq([
    ['区块（Block）', '<p>页面中可复用的部分，以表格形式编写，由 <code>blocks/</code> 文件夹中的 JavaScript 和 CSS 渲染。</p>'],
    ['分区（Section）', '<p>页面中由水平线分隔的部分。分区可以通过 Section Metadata 区块设置样式。</p>'],
    ['默认内容（Default content）', '<p>区块之外的标题、段落、列表、链接和图片。</p>'],
    ['Metadata 区块', '<p>页面末尾的一张表格，用来设置标题、描述、图片和其他属性。参见<a href="/metadata">元数据</a>。</p>'],
    ['片段（Fragment）', '<p>内容会被包含到其他页面中的页面，例如导航和页脚。</p>'],
    ['内容片段（Content Fragment）', '<p>在 AEM as a Cloud Service 中创作、以 JSON 形式交付的结构化内容。参见<a href="/content-fragments">内容片段</a>。</p>']])),
  sec('<h2>交付</h2>', faq([
    ['预览（.aem.page）', '<p>页面上线前用来检查的地址。</p>'],
    ['线上（.aem.live）', '<p>访客通过 CDN 访问的已发布地址。</p>'],
    ['查询索引（Query index）', '<p>已发布页面的 JSON 列表，由 <code>helix-query.yaml</code> 生成。搜索和列表区块会读取它。参见<a href="/search">搜索</a>。</p>'],
    ['Sidekick', '<p>用于预览、发布和其他页面操作的浏览器扩展。</p>'],
    ['hreflang', '<p>告诉搜索引擎应展示页面哪个语言版本的标签。参见<a href="/translate-site">翻译你的网站</a>。</p>'],
    ['区域设置（Locale）', '<p>网站的一个语言版本，这里是 <code>/de</code> 或 <code>/zh</code> 这样的文件夹，各自拥有导航、页脚和查询索引。</p>'],
    ['过期页面（Stale page）', '<p>源文档已被删除但仍在线上的页面。参见<a href="/stale-pages">过期页面</a>。</p>']])))

ZH_NAV = ('<body><header></header><main><div><p>Edge Delivery Services 指南</p></div><div><ul>'
  '<li><a href="/zh/guides">指南</a><ul>'
  '<li><a href="/setup">设置</a></li><li><a href="/starter-code">起始代码</a></li><li><a href="/add-site-to-cloud-manager">将站点添加到 Cloud Manager</a></li><li><a href="/migrate-to-eds">从 AEM 迁移</a></li><li><a href="/build-your-site">构建你的网站</a></li>'
  '<li><a href="/create-a-block">创建区块</a></li><li><a href="/dalive-config">da.live 配置</a></li><li><a href="/zh/official-docs">官方文档</a></li>'
  '<li><a href="/metadata">元数据</a></li><li><a href="/assets">AEM Assets</a></li><li><a href="/content-fragments">内容片段</a></li><li><a href="/search">搜索</a></li>'
  '<li><a href="/locales">区域设置</a></li><li><a href="/translate-site">翻译</a></li><li><a href="/stale-pages">过期页面</a></li><li><a href="/stale-page-check-utility">过期页面检查</a></li>'
  '<li><a href="/integrate-mcp-server">AI MCP 集成</a></li><li><a href="/admin-tools">管理工具</a></li></ul></li>'
  '<li><a href="/blogs">博客</a></li><li><a href="/zh/faq">常见问题</a></li><li><a href="/zh/glossary">术语表</a></li><li><a href="/embitel">与 Embitel 合作</a></li></ul></div>'
  '<div><p><strong><a href="/starter-code">获取起始代码</a></strong></p></div></main><footer></footer></body>')
ZH_FOOTER = ('<body><header></header><main>'
  '<div><p><strong>Edge Delivery Services 指南</strong></p><p>清晰的分步指南，帮助你用 da.live 构建、本地化并维护快速的 AEM Edge Delivery Services 网站。</p></div>'
  '<div><p><strong>指南</strong></p><ul><li><a href="/setup">设置</a></li><li><a href="/starter-code">起始代码</a></li><li><a href="/build-your-site">构建你的网站</a></li><li><a href="/migrate-to-eds">从 AEM 迁移</a></li><li><a href="/search">搜索</a></li></ul></div>'
  '<div><p><strong>资源</strong></p><ul><li><a href="/zh/guides">全部指南</a></li><li><a href="/zh/faq">常见问题</a></li><li><a href="/zh/glossary">术语表</a></li><li><a href="/zh/official-docs">官方文档</a></li><li><a href="https://www.aem.live/docs/">官方文档（aem.live）</a></li></ul></div>'
  '<div><p>由 <strong style="display:inline"><a href="/embitel">Embitel Technologies</a></strong> 呈现 · <a href="/embitel">与我们一起构建你的 Edge Delivery Services 网站</a>。这是用 da.live 创作的 Edge Delivery Services 示例指南，示例中的所有名称均为占位符。</p></div>'
  '</main><footer></footer></body>')

# ---------------------------------------------------------------- official docs hub (descriptions translated)
HUB_DESC = {
 'de': {
  'cats': {'Build': 'Bauen', 'Administer': 'Verwalten', 'Author': 'Erstellen', 'Launch': 'Livegang', 'Resources': 'Ressourcen'},
  'desc': ['Einen ersten Block und eine erste Website Schritt für Schritt bauen.', 'Was jeder Ordner und jede Datei eines EDS-Projekts tut.', 'Wie Tabellen zu Block-Markup werden, Namen und Varianten.', 'Praxiserprobte Blöcke als Vorlagen.', 'Wiederverwendbare Widgets für EDS-Projekte.', 'Tabellen als JSON für Ihre Blöcke bereitstellen.', 'Query-Indizes mit helix-query.yaml aufbauen.', 'Lighthouse-Werte bei 100 halten.', 'Das Favicon einrichten.', 'HTTP-Antwortheader hinzufügen.', 'Branches, Reviews und Teamgewohnheiten.', 'Org- und Site-Konfigurationstabellen in da.live.', 'Blöcke, Vorlagen und Icons für Autoren.', 'Die Berechtigungstabelle: Pfade, Gruppen und Aktionen.', 'Das Prepare-Menü einrichten.', 'Den Konfigurationsdienst von Edge Delivery einrichten.', 'Tabellen und Konfigurationstabellen bearbeiten.', 'Den Inhaltsbrowser und die Einstellungen nutzen.', 'Überblick über das Authoring.', 'Authoring mit dem Universal Editor.', 'Tabelle mit Key und Text für gemeinsame Texte.', 'Metadaten für viele Seiten per Tabelle festlegen.', 'Eine Sitemap erzeugen.', 'Was vor dem Livegang zu prüfen ist.', 'Weiterleitungen per Tabelle einrichten.', 'Das von Adobe verwaltete CDN nutzen.', 'Eigenes CDN: Cloudflare.', 'Eigenes CDN: Fastly.', 'Eigenes CDN: Akamai.', 'Eigenes CDN: CloudFront.', 'Das CDN beim Veröffentlichen leeren.', 'Vorschau, Veröffentlichung und Werkzeuge im Browser.', 'Häufig gestellte Fragen.', 'Wie Edge Delivery Services funktioniert.', 'Vorschau, Live und Branches.', 'Das Sicherheitsmodell der Plattform.', 'Was Sie nicht auf EDS bauen sollten.', 'Von AEM-Authoring veröffentlichen.', 'Component-Definition-JSON für den Universal Editor.'],
  'title': 'Offizielle Dokumentation zu AEM Edge Delivery: ein durchsuchbarer Link-Hub',
  'seo': 'Durchsuchen und filtern Sie die offizielle aem.live-Dokumentation zu Edge Delivery Services: Bauen, Verwalten, Erstellen, Livegang und Ressourcen, mit kurzen Beschreibungen.',
  'tags': 'aem.live doku, edge delivery services dokumentation, eds doku, da.live doku',
  'h1': 'Die offizielle AEM-Edge-Delivery-Dokumentation an einem durchsuchbaren Ort',
  'intro': 'Das sind die offiziellen Seiten auf aem.live, auf denen die Anleitungen dieser Website aufbauen. Suchen Sie nach Thema oder filtern Sie nach Bereich. Jeder Link öffnet die offizielle Seite in einem neuen Tab. Die offiziellen Seiten sind auf Englisch.',
  'note': 'Den vollständigen Index der Dokumentation finden Sie unter <a href="https://www.aem.live/docs/">aem.live/docs</a>. Seiten können umziehen. Nutzen Sie den Index, falls ein Link nicht mehr funktioniert.',
  'start': 'Hier starten',
 },
 'zh': {
  'cats': {'Build': '构建', 'Administer': '管理', 'Author': '创作', 'Launch': '上线', 'Resources': '资源'},
  'desc': ['一步一步构建第一个区块和网站。', '了解 EDS 项目中每个文件夹和文件的作用。', '表格如何变成区块标记，以及命名和变体。', '经过生产验证的区块，可作为参考蓝本。', '可在 EDS 项目中复用的小组件。', '把表格作为 JSON 提供给你的区块。', '用 helix-query.yaml 构建查询索引。', '让 Lighthouse 分数保持 100。', '设置网站图标。', '添加 HTTP 响应头。', '分支、评审和团队协作习惯。', 'da.live 中的组织和站点配置表。', '为作者提供区块、模板和图标。', '权限表：路径、群组和操作。', '设置 Prepare 菜单。', '设置 Edge Delivery 配置服务。', '编辑表格和配置表。', '使用内容浏览器和设置。', '创作概览。', '使用 Universal Editor 创作。', '用于共享文本的 Key 和 Text 表格。', '用表格为大量页面设置元数据。', '生成站点地图。', '上线前需要检查的事项。', '用表格设置重定向。', '使用 Adobe 托管的 CDN。', '自带 CDN：Cloudflare。', '自带 CDN：Fastly。', '自带 CDN：Akamai。', '自带 CDN：CloudFront。', '发布时清除 CDN 缓存。', '在浏览器中预览、发布和使用工具。', '常见问题。', 'Edge Delivery Services 的工作原理。', '预览、线上和分支。', '平台的安全模型。', '不应该在 EDS 上构建的内容。', '从 AEM 创作环境发布。', '用于 Universal Editor 的组件定义 JSON。'],
  'title': 'AEM Edge Delivery 官方文档：可搜索的链接中心',
  'seo': '搜索并筛选 aem.live 上关于 Edge Delivery Services 的官方文档：构建、管理、创作、上线和资源，每页都有简短说明。',
  'tags': 'aem.live 文档, edge delivery services 文档, eds 文档, da.live 文档',
  'h1': '一站式查找 AEM Edge Delivery 官方文档',
  'intro': '这些是本站指南所依据的 aem.live 官方页面。可按主题搜索，也可按类别筛选。每个链接都会在新标签页中打开官方页面，官方页面为英文。',
  'note': '完整的文档索引在 <a href="https://www.aem.live/docs/">aem.live/docs</a>。页面可能会移动，如果某个链接失效，请使用该索引。',
  'start': '从这里开始',
 },
}
for loc in ('de', 'zh'):
    d = HUB_DESC[loc]
    assert len(d['desc']) == len(HUB), (loc, len(d['desc']), len(HUB))
    rows = [[d['cats'][c], t, f'<a href="https://www.aem.live{u}">https://www.aem.live{u}</a>', d['desc'][i]] for i, (c, t, u, _) in enumerate(HUB)]
    cta = {'de': [('Einen Block erstellen (EN)', 'Der komplette Ablauf mit Karussell-Beispiel.', '/create-a-block', 'Zur Anleitung'), ('da.live konfigurieren (EN)', 'Bibliothek, Berechtigungen und Konfigurationstabellen mit Generatoren.', '/dalive-config', 'Zur Anleitung'), ('Website einrichten (EN)', 'Repository, Cloud Manager, da.live und die erste Synchronisierung.', '/setup', 'Zur Anleitung')],
           'zh': [('创建区块（英文）', '完整流程，附轮播示例。', '/create-a-block', '阅读指南'), ('配置 da.live（英文）', '区块库、权限和配置表，附生成器。', '/dalive-config', '阅读指南'), ('设置你的网站（英文）', '代码仓库、Cloud Manager、da.live 和首次同步。', '/setup', '阅读指南')]}[loc]
    lpage(loc, 'official-docs', d['title'], d['seo'], d['tags'],
          sec(f'<h1>{d["h1"]}</h1><p>{d["intro"]}</p>', blk('link-hub', rows)),
          sec(f'<h2>{d["start"]}</h2>', blk('cards', [lcard(*c) for c in cta])),
          sec(note(d['note'], 'tip')),
          guide=({'de': 'Ressourcen', 'zh': '资源'}[loc], 8))


# ---------------------------------------------------------------- Embitel page (de, zh)
EMB = {
 'de': dict(
  title='Ihre Edge-Delivery-Services-Website mit Embitel', desc='Wie Embitel Technologies Ihnen hilft, eine schnelle Edge-Delivery-Services-Website mit da.live zu entwerfen, zu bauen, zu migrieren und zu betreiben.', tags='embitel, eds, aem, services',
  h1='Ihre Website auf Edge Delivery Services, gebaut mit Embitel',
  intro='Diese Anleitungs-Website ist selbst ein Edge-Delivery-Services-Projekt: in da.live erstellt, aus Ihrem eigenen Repository ausgeliefert und von Haus aus schnell. Embitel Technologies kann dasselbe für Ihre Marke bauen.',
  hwhy='Warum mit Embitel arbeiten', whyp='Edge Delivery Services belohnt Teams, die die Plattform und die Menschen kennen, die damit arbeiten. Das können Sie von Embitel Technologies erwarten.',
  cards=[('Tiefe Edge-Delivery-Erfahrung', 'Wir bauen auf AEM Edge Delivery Services mit da.live-Authoring, eigenen Blöcken und Cloud Manager, nicht auf einem beliebigen Web-Stack.', '/setup'),
         ('Eigene Blöcke und Integrationen', 'Karussells, Suche, interaktive Komponenten und datengetriebene Blöcke in einfachem JavaScript und CSS, das Ihr Team lesen und besitzen kann.', '/create-a-block'),
         ('Migration ohne Rätselraten', 'Ein klarer Plan vom Content-Audit bis zum Livegang, mit Weiterleitungen, Metadaten und Prüfung veralteter Seiten.', '/migrate-to-eds'),
         ('Mehrsprachig von Anfang an', 'Sprachordner, Navigation je Sprache, hreflang und Sitemaps, so wie bei genau dieser Website.', '/translate-site'),
         ('Dokumentiert und übergeben', 'Schritt-für-Schritt-Runbooks, damit Autoren und Entwickler am Tag nach dem Livegang ohne uns arbeiten können.', '/guides'),
         ('KI-gestützte Workflows', 'MCP-Server und Agent Skills, sicher für Autoren und Entwickler eingerichtet. Die Anleitung zeigt, wie es funktioniert.', '/integrate-mcp-server')],
  cta='Zur Anleitung',
  hchoose='Warum Teams diesen Ansatz wählen',
  choose=['<strong>Sie besitzen den Code.</strong> Ihr Repository, Ihre Blöcke, keine Vorlage, die synchron gehalten werden muss.', '<strong>Autoren behalten die Kontrolle.</strong> Seiten werden in da.live wie Dokumente geschrieben, mit wiederverwendbaren Blöcken.', '<strong>Schnell durch Konstruktion.</strong> Einfaches JavaScript und schlankes CSS halten das Seitengewicht niedrig und die Core Web Vitals gesund.', '<strong>Suche und SEO eingebaut.</strong> Strukturierte Daten, Metadaten, Sitemaps und Sprach-Tags sind Teil der Vorlage.', '<strong>Klare nächste Schritte.</strong> Sie können das Muster auf dieser Live-Website ausprobieren, bevor Sie sich festlegen.'],
  hrun='So kann ein Projekt ablaufen',
  run=['<strong>Entdecken.</strong> Aktuelle Website, Inhaltstypen, Integrationen und Ziele prüfen und festlegen, was zu Edge Delivery Services wechselt.', '<strong>Entwerfen und modellieren.</strong> Jede Vorlage und Komponente einem Block zuordnen und das Content-Modell für Autoren festlegen.', '<strong>Bauen.</strong> Repository, da.live-Site und Cloud-Manager-Verbindung einrichten, dann Blöcke und Stile bauen. Siehe <a href="/setup">Einrichtung</a> und <a href="/starter-code">Starter-Code</a>.', '<strong>Migrieren.</strong> Inhalte mit dem Importer übernehmen und Seite für Seite prüfen. Siehe <a href="/migrate-to-eds">Migration von AEM</a>.', '<strong>Livegang.</strong> Vorschau, Tests, Veröffentlichung, Weiterleitungen, Metadaten, Suche und Sprachen. Siehe <a href="/build-your-site">Website aufbauen</a> und <a href="/locales">Locales</a>.', '<strong>Betreuung.</strong> Autoren schulen, Runbooks übergeben und die Website gesund halten.'],
  htouch='Kontakt aufnehmen', touch='Erzählen Sie uns von Ihrer Website, und wir zeigen Ihnen, wie sie auf Edge Delivery Services aussieht.',
  email='E-Mail', web='Web', tnote='<strong>Präsentiert von Embitel Technologies.</strong> Die Kontaktdaten sind Platzhalter. Ersetzen Sie sie vor der Weitergabe durch echte Vertriebskontakte. Ergänzen Sie außerdem nur Referenzen und Zertifizierungen, die Sie belegen können.'),
 'zh': dict(
  title='与 Embitel 一起构建你的 Edge Delivery Services 网站', desc='Embitel Technologies 如何帮助你设计、构建、迁移和运行用 da.live 创作的快速 Edge Delivery Services 网站。', tags='embitel, eds, aem, 服务',
  h1='在 Edge Delivery Services 上构建你的网站，与 Embitel 一起',
  intro='这个指南网站本身就是一个 Edge Delivery Services 项目：在 da.live 中创作，从你自己的代码仓库交付，天生就很快。Embitel Technologies 可以为你的品牌构建同样的网站。',
  hwhy='为什么选择 Embitel', whyp='Edge Delivery Services 更适合既了解平台、又了解使用者的团队。以下是你可以从 Embitel Technologies 期待的。',
  cards=[('深入的 Edge Delivery 经验', '我们基于 AEM Edge Delivery Services，使用 da.live 创作、自定义区块和 Cloud Manager，而不是通用的网站技术栈。', '/setup'),
         ('自定义区块与集成', '轮播、搜索、交互组件和数据驱动的区块，用你的团队能读懂并拥有的原生 JavaScript 和 CSS 编写。', '/create-a-block'),
         ('不靠猜测的迁移', '从内容审计到上线的清晰计划，包含重定向、元数据和过期页面检查，不遗漏任何内容。', '/migrate-to-eds'),
         ('从第一天起支持多语言', '语言文件夹、按语言区分的导航、hreflang 和站点地图，和本站的做法一致。', '/translate-site'),
         ('有文档，可交接', '分步操作手册，让作者和开发者在上线后的第二天就能独立工作。', '/guides'),
         ('AI 辅助工作流', '为作者和开发者安全配置 MCP 服务器和 Agent 技能。指南介绍了具体做法。', '/integrate-mcp-server')],
  cta='阅读指南',
  hchoose='为什么团队选择这种方式',
  choose=['<strong>代码归你所有。</strong>你的仓库、你的区块，无需保持模板同步。', '<strong>作者掌控内容。</strong>在 da.live 中像写文档一样创建页面，并复用区块。', '<strong>天生就快。</strong>原生 JavaScript 和精简 CSS 让页面体积小，核心网页指标保持健康。', '<strong>内置搜索和 SEO。</strong>结构化数据、元数据、站点地图和语言标签都是模板的一部分。', '<strong>下一步很清楚。</strong>在做出承诺之前，你可以先在这个线上站点上体验这种模式。'],
  hrun='项目可以这样进行',
  run=['<strong>了解。</strong>梳理现有网站、内容类型、集成和目标，确定哪些内容迁移到 Edge Delivery Services。', '<strong>设计与建模。</strong>把每个模板和组件对应到区块，并确定作者使用的内容模型。', '<strong>构建。</strong>设置仓库、da.live 站点和 Cloud Manager 连接，然后构建区块和样式。参见<a href="/setup">设置指南</a>和<a href="/starter-code">起始代码</a>。', '<strong>迁移。</strong>用导入工具迁移内容，并逐页检查。参见<a href="/migrate-to-eds">从 AEM 迁移</a>。', '<strong>上线。</strong>预览、测试、发布，设置重定向、元数据、搜索和多语言。参见<a href="/build-your-site">构建你的网站</a>和<a href="/locales">区域设置</a>。', '<strong>支持。</strong>培训作者，交接操作手册，并保持网站健康。'],
  htouch='联系我们', touch='告诉我们你的网站，我们会向你展示它在 Edge Delivery Services 上的样子。',
  email='邮箱', web='网站', tnote='<strong>由 Embitel Technologies 呈现。</strong>联系方式为占位符，分享给客户之前请替换为真实的销售联系方式。另外，只添加你能提供证明的案例和认证。'),
}
for loc, d in EMB.items():
    lpage(loc, 'embitel', d['title'], d['desc'], d['tags'],
      sec(f'<h1>{d["h1"]}</h1><p>{d["intro"]}</p>'),
      sec(f'<h2>{d["hwhy"]}</h2><p>{d["whyp"]}</p>', blk('cards', [lcard(*c[:3], d['cta']) for c in d['cards']])),
      sec(f'<h2>{d["hchoose"]}</h2>', ul(d['choose'])),
      sec(f'<h2>{d["hrun"]}</h2>', steps(d['run'])),
      sec(f'<h2 id="get-in-touch">{d["htouch"]}</h2><p>{d["touch"]}</p><ul><li>{d["email"]}: <a href="mailto:contact@example.com">contact@example.com</a></li><li>{d["web"]}: <a href="https://www.example.com">www.example.com</a></li></ul>', note(d['tnote'], 'tip')))

exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gen_mcp.py'), encoding='utf-8').read(), 'gen_mcp.py', 'exec'))

for loc, nav_html, foot in (('de', DE_NAV, DE_FOOTER), ('zh', ZH_NAV, ZH_FOOTER)):
    os.makedirs(os.path.join(OUT, loc), exist_ok=True)
    open(os.path.join(OUT, loc, 'nav.html'), 'w').write(nav_html)
    open(os.path.join(OUT, loc, 'footer.html'), 'w').write(foot)
