# CURRENT STATE — HMOS / HOLSTORY

Updated: 2026-09-09<br>
Lifecycle state: `STABILIZATION`<br>
Release state: `BLOCKED`<br>
Phase 28 operational authorization: `USER_CONFIRMED_AUTHORIZED_NOT_YET_EXECUTED`<br>
Phase 28 technical readiness: `TECHNICAL_PREREQUISITES_BLOCKED`<br>
Phase 27 preparation: `PREPARATION_ONLY_ALL_OPERATIONS_HARD_LOCKED`<br>
Phase 27 preparation integration: `INTEGRATED_PRIVATE_ORIGIN_SYNCED`<br>
Phase 26 preparation: `PREPARATION_ONLY_ALL_OPERATIONS_HARD_LOCKED`<br>
Phase 26 preparation integration: `INTEGRATED_PRIVATE_ORIGIN_SYNCED`<br>
Phase 25 native execution: `AUTHORIZED_NOT_YET_EXECUTED`<br>
Phase 25 preparation integration: `INTEGRATED_PRIVATE_ORIGIN_SYNCED`<br>
Canonical stabilization integration: `COMPLETE_PRIVATE_ORIGIN_SYNCED_AT_46FD147`

## Immediate owner-visible status

- 09.09.2026 выполнена техническая синхронизация уже утверждённого правила:
  валидатор размерного пакета `1.8` проверяет утверждённую владельцем тройку
  `Тип картины` только для `КИ1487(28х35)`: `интерьерная`, `настенная`,
  `декоративная`. Прямой ответ владельца «да» от 09.09.2026 заменяет прежнюю
  формулировку `интерьерная картина` и ожидание двух значений для этого SKU.
  Скриншоты показывают другую карточку, КИ1486 размером 35×44, с индикатором
  `3/3`; это не live-проверка КИ1487 и не подтверждение сохранения в WB.
  Перед загрузкой остаётся обязательной техническая проверка точной карточки
  КИ1487 и допустимости значений. Группа, паспорт целиком и загрузка не приняты.
  Создание новой квитанции источников заблокировано до отдельной миграции
  закреплённого хэша сканера: `CATALOG_RECEIPT_PIPELINE_MIGRATION_REQUIRED`.
  Историческая квитанция сохранена без изменений и остаётся валидной.
  Проверка памяти `2.9` закрепляет этот статус и новую утверждённую тройку в
  существующих точках входа.
  Поздним прямым ответом «да» от 09.09.2026 владелец согласовал удаление только
  точного запроса `картина с цветами` из активного SEO КИ1487(28х35).
  Характеристика `Картина с цветами` сохранена. Действуют 23 активных и
  15 резервных запросов, всего 38 уникальных; остальные строки и правило
  запрета точных пересечений не изменены. Согласованный точный повтор устранён;
  более длинные запросы с этой подстрокой сохранены. Это не утверждение
  полного паспорта, группы, соседей или загрузки.
- В цветочном пилоте владелец подтвердил раздельный отбор цветов в вазах и
  подборки с эффектом импасто. Действующая десятка только для 28х35:
  **КИ598, КИ2008, КИ1487, КИ1488, КИ2977, КИ914, КИ1101, КИ1136, КИ935, КИ936**.
  Прежним прямым ответом «да» владелец добавил КИ935(28х35) и КИ936(28х35)
  в рабочий отбор и подтвердил вертикальную ориентацию обоих точных товаров.
  Ожидание включения и ориентации этих двух закрыто, но не приёмка группы.
  КИ1101 и КИ1136 добавлены прямым ответом «да» от 09.09.2026 после разрешённого
  просмотра только КИ396, КИ1101 и КИ1136. Их файлы до и после просмотра
  совпали по SHA-256; независимая оценка подтвердила изображённый эффект
  густых мазков у новых двух. КИ396 в ядро не включена, предложение о нежных
  цветочных композициях для неё не является назначением отдельной группы.
  Первоначальная ошибочная четвёрка больше не применяется.
  По ранее разрешённому визуальному просмотру КИ328 изображает розы в вазе.
  КИ373 и КИ384 не включены в подтверждённый состав;
  остальные цветы ещё предстоит распределить по совместимости. Это ядро
  рабочего отбора, а не готовые группы WB или назначенные соседи всех размеров.
  Эффект импасто не является подтверждением настоящей рельефной краски:
  техника изготовления остаётся цифровой печатью. См.
  `decisions/2026-09-03-pilot-flowers-vases-and-impasto-separation.md`.
  09.09.2026 в том же решении восстановлены точные списки из главной истории:
  23 картины разрешённого просмотра и первоначальные 28 кандидатов. После
  дополнений КИ1101/КИ1136, затем КИ935/КИ936 из 28 девять входят в рабочее
  ядро импасто, шесть ранее предложены для вазового направления,
  13 ещё не распределены. КИ914 добавлена позднее вне этих 28.
  Прежние этапы 5 + 6 + 17 и 7 + 6 + 15 сохранены как история.
  Список 31 из отчёта на 80 не подменяет первоначальные 28. Все три перечня
  разведены по источнику и статусу; это не приёмка финальных групп.
  Для `КИ581(28х35)` владелец подтвердил вертикальную ориентацию, но выразил
  сомнение в соответствии эффекту импасто. Поэтому товар не включён в рабочее
  ядро импасто; его визуальная и классификационная пригодность для этой
  подборки остаётся неподтверждённой.
  Дополнительная read-only сверка зарегистрированных Excel подтвердила для
  прежней пятёрки без КИ914 30/30 точных размерных связей Seller/WB/barcode; все
  26 исходных книг остались побайтно неизменными. Это не проверка магазина
  онлайн и не расширение действующей квитанции 90 SKU. Позднее владелец прямо
  подтвердил вертикальную ориентацию товаров КИ1487(28х35), КИ1488(28х35) и
  КИ2977(28х35), а также включение КИ914 в подборку. Другие размеры этих трёх
  картин и ориентация товара КИ914 этим ответом не подтверждены автоматически.
  Последующая отдельная сверка КИ914 подтвердила ещё 6/6 полных точных связей
  Seller/WB/barcode. Суммарно для прежней шестёрки подтверждены 36/36 размерных связей
  двумя проверками на том же неизменённом наборе источников; прежние 30/30
  не выдаются за самостоятельную проверку всей шестёрки. Ориентация товара
  КИ914(28х35) позднее прямо подтверждена владельцем как вертикальная.
  Для всех десяти пилотных товаров 28х35 ориентация подтверждена:
  у КИ1101 и КИ1136 она есть в принятой матрице и квитанции 90 SKU,
  у новых КИ935 и КИ936 — в последнем прямом ответе владельца;
  эти подтверждения не переносятся на другие размеры КИ914, КИ935 и КИ936. Светлая полоска
  на исходнике сохраняется без изменений. Квитанция 90 SKU, группы и паспорта
  не расширены. По существующим текстам подготовлены отдельные обоснования
  всех 15 пар прежней шестёрки: общая рамка — декоративные цветочные картины с изображённым
  эффектом импасто, но не единые «пионы» или «пастельные цветы». Результат
  сохранён в том же решении как предложение, не окончательная приёмка группы.
  Для восьмёрки подготовлены ещё 13 отдельных текстовых обоснований; вместе
  со старыми 15 они покрывают 28 разных пар без пропусков и повторов.
  Это полнота перечня предложений, не окончательная приёмка совместимости.
  Позднее по отдельному разрешению завершён совместный визуальный просмотр
  восьми: основная и независимая проверки 8/8, исходники до/после неизменны.
  В прежней восьмёрке наиболее неоднородны пары КИ914 — КИ2977 и КИ914 — КИ1488; они требуют
  решения, а не автоматического исключения. Затем владелец разрешил просмотр
  12 точных дополнительных кандидатов и фиксацию результатов: обе проверки
  12/12 завершены, исходники до/после неизменны. Предложение КИ935/КИ936
  позднее принято владельцем для рабочего отбора только 28х35. КИ1088 —
  по-прежнему отдельное обсуждение из-за орнаментальной манеры,
  КИ2951 — скорее для цветочной абстракции; эти две картины не включены.
  Точные списки, пути, SHA-256 и наблюдения обоих этапов сохранены в разделе
  «Разрешённый просмотр восьмёрки и 12 дополнительных кандидатов» того же
  решения. Последующее включение КИ935/КИ936 сохранено в разделе
  «Подтверждённое дополнение: КИ935 и КИ936, только 28х35». Текущий состав —
  десять, разбиение исходных 28 — 9 + 6 + 13. По сохранённым наблюдениям
  подготовлены 17 новых сравнений, вместе со старыми 28 — все 45 пар.
  Они приведены в разделе «Предварительное сравнение 17 новых пар десятки»
  того же решения. Конкретная опора КИ935 — КИ936 — белые цветы, зелень
  и изображённая фактура. Последним ответом «спорно, если других вариантов
  нет, то да» владелец условно допустил четыре пары КИ935/КИ936
  с КИ1488/КИ2977 только как запасной вариант при отсутствии более подходящих
  альтернатив. Это отсутствие пока не доказано; следующий шаг — поиск
  альтернатив по существующим источникам, не безусловная приёмка пар.
  См. «Условное согласие на четыре спорные пары — 09.09.2026» того же решения.
  Остальные 41 пара, финальная группа и другие размеры этим ответом
  не утверждены. Никто не исключён, потребности
  покупателя остаются гипотезами, не утверждённым SEO. Это не новый
  совместный просмотр десяти и не полная приёмка совместимости.
  Поисковая совместимость, достаточность малой группы
  и баланс каталога не доказаны; новая квитанция и размерные связи не созданы.
  Отчёт на 80 работ — выборка, не полный тематический поиск фотобанка.
  Новые паспорта, SEO и окончательная группа этим дополнением не утверждены.
  Ранее владелец разрешил этап: шесть черновиков паспортов только 28х35.
  Задача `01a06616-d477-7602-b427-7d908fad411b` создана с усилием `xhigh`;
  она завершена, результаты Markdown/XLSX получены отдельно от действующих
  данных. Главная задача проверила их как черновики для владельца: 6/6 точных
  связей WB, 24 активных и 10 резервных запросов на SKU, 54/54 формулы с
  сохранёнными правильными результатами. Независимые текстовая и техническая
  проверки пройдены; читаемость текстовых таблиц пяти листов проверена.
  В новых описаниях устранены повторы выбранных получателей подарка и поводов;
  утверждённая основа v1 сохранена. Неизвлечённые исходные поля остаются
  пустыми. Пути, хеши и ограничения записаны в том же решении. Позднее владелец
  ответом «принято» утвердил четыре названия только для пилота 28х35:
  КИ1487 — «Цветы на мятном фоне», КИ1488 — «Розовый пион», КИ2977 —
  «Фантазийный цветок», КИ914 — «Подсолнухи». Основные названия КИ598/КИ2008
  сохраняют прежнее утверждение v1. Следующий шаг — приёмка полных наименований
  карточек WB, описаний, активного SEO и остальных предлагаемых полей;
  окончательная группа требует отдельной проверки. Исходники, Registry,
  Product Data и WB не изменены; готовность размерных паспортов не заявлена.
  Сопоставление двух зарегистрированных текстовых аналитических отчётов
  подтвердило общий товарный спрос на интерьерные картины для стены, но не
  отдельный поисковый кластер импасто или попарную совместимость шестёрки.
  Узкое пионовое направление из пилота КИ1489(35х44) не переносится на все
  цветочные картины. Старый пакет и новый пилот использованы равноправно;
  границы и источники сохранены в том же решении цветочного пилота.
  Полное чтение 15 листов зарегистрированного SEO-пакета v0.4 отделило рабочий
  запрос «картина с цветами» без измеренной частоты от показателя MarketGuru
  1 518 по картинам по номерам; показатель другой ветки не переносится на КИ.
  У КИ598 и КИ2008 уже действует утверждённая рабочая основа v1 — «Розовые
  цветы» и «Пастельные цветы». Она сохраняется вместе с альтернативными
  названиями, сюжетами и SEO; это не готовые отдельные паспорта всех размеров.
  Точные ячейки, источники утверждения и границы сохранены в том же решении.
  04.09.2026 владелец сообщил, что платный тариф MPSTATS закончился.
  Разрешённая повторная read-only проверка шести точных SKU в восстановленной
  задаче `01a04a2f-30b5-78f1-8c2c-47106b2a8612` не получила новых данных и не
  создала нового отчёта. Существующие выгрузки и отчёты от 29.08.2026 остаются
  действующей аналитической основой и используются наравне с другими
  зарегистрированными данными в границах своей даты и области охвата. Они
  подтверждают сохранённые общие запросы и показатели, но не доказывают
  новую частотность, позицию или видимость этих шести SKU на 04.09.2026.
  Восстановленная рабочая задача снова архивирована после завершения без
  результата; главный координационный чат не архивировался.
  Позднее владелец подтвердил для `КИ1487(28х35)` полное наименование
  `Картина на холсте Цветочная композиция 28х35 см` и согласовал разделение
  полей: главный поисковый смысл передаётся полным `Наименованием`; `картина
  на стену` используется в полном наименовании, SEO и естественном описании;
  `картина на холсте` — в полном наименовании и SEO, а материал хранится
  отдельно. Для `Тип картины` КИ1487(28х35) прежняя формулировка
  `интерьерная картина` заменена прямым решением от 09.09.2026 на точное
  значение `интерьерная` в составе утверждённой тройки. `Наименование картины`
  описывает изображённый сюжет и не объявляется главным запросом только по
  факту заполнения. Позднее владелец подтвердил три значения этого поля:
  `Цветочная композиция`, `Картина с цветами`, `Белые и оранжевые цветы`.
  Прежние общие предложения и единственное `Цветы на мятном фоне` ими
  заменены только для этого точного SKU. Паспорт, Registry, Product Data,
  агрегатор, генератор и WB не изменялись.
  Владелец затем отдельно подтвердил для `КИ1487(28х35)` точный расширенный
  текст описания и три тройки характеристик: `Назначение подарка` — `Подруге`,
  `Сестре`, `Коллеге для неё`; `Повод` — `День рождения`, `Новоселье`, `Просто
  так`; `Особенности картины` — `с креплением`, `Изображение продолжается по
  бокам`, `Высокая детализация изображения`. Значения проходят действующие
  контролируемые списки, а подарочный абзац описания использует другие
  адресаты и поводы. Отдельным ответом владелец подтвердил `Рисунок картины`
  — единственное значение `цветы и растения`, а также три значения `Цвет` —
  `белый`, `оранжевый`, `зеленый`. Решение относится только к точному
  `КИ1487(28х35)`. Подтверждённые три значения `Наименование картины` приведены
  выше. Владелец затем подтвердил отдельный внутренний SEO-набор этого точного
  SKU: после согласованного удаления точного повтора 09.09.2026 действуют
  23 активных и 15 резервных запросов, всего 38 уникальных. Сохранённые
  измерения есть только у первых четырёх общих запросов; остальные 34 остаются
  подтверждёнными рабочими гипотезами без заявления частотности. Набор не
  загружается механически в одно поле WB и не переносится на другие размеры.
  Для поля `Тип картины` владелец подтвердил все три точных значения:
  `интерьерная`, `настенная`, `декоративная`. Перед любой загрузкой обязательна
  техническая проверка актуального поля точной карточки и допустимых значений
  категории WB. Группа и соседи также
  остаются на согласовании; старый черновик не переписан и паспорт целиком не
  принят.
  В разрешённом read-only режиме существующий Excel-сканер подтвердил точную
  связь `КИ1487(28х35)` с WB `1328482244` и баркодом `2054176084416` и извлёк
  13 разрешённых исходных полей без применения. Единственное предупреждение —
  различие регистра категории (`Картины` в WB, `картины` в upload); для поля
  сохранён приоритет WB. Цена `1516` действительна только на дату исходного
  upload-файла. Registry, Product Data, WB, источники и исторический receipt
  остались неизменными; паспорт целиком этим не утверждён.
- По прямому разрешению владельца от 03.09.2026 исправлены два устаревших
  утверждения в `START_HERE.md`: расширенный словарь особенностей уже
  утверждён, а активный SEO-набор каждого точного размерного артикула содержит
  `20–30` запросов. Правило обязательного `с креплением` и ещё двух правдивых
  значений, отсутствие жёсткого предела полного SEO-пула и ориентиры пула/резерва
  восстановлены по существующему решению 30.08.2026, без нового бизнес-решения.
  Существующий `stabilization/verify_continuity_memory_v2.py` версии `2.6`
  теперь проверяет эти правила в действующем разделе `START_HERE.md` и
  блокирует известные старые утверждения даже рядом с правильным текстом.
  Проверка памяти не заменяет содержательную приёмку паспортов и групп и не
  снимает блокировку Release. Товарные данные и изображения не изменены.
- Codex thread `01a0338b-a48c-7de1-8fc4-4d84b2f46ac1` is the owner-confirmed
  main coordination task for HMOS / Holstory. Its active goal is to collect,
  verify and reconcile results from other tasks, maintain one current project
  truth, explain decisions, distribute owner-approved bounded work and return
  confirmed results to the existing memory system. Heavy research, mass
  audits, development and render work are delegated to separate worker tasks;
  the main task performs integration, updates existing control files and makes
  reviewed exact-scope commits and pushes to the current private branch. It
  remains active and may
  be archived or replaced only by a later direct owner instruction naming this
  exact task. See
  `decisions/2026-08-26-main-coordination-task-role-and-goal.md`.
- Владелец подтвердил, что все новые документы и новые записи проекта должны
  быть на русском языке. Для КИ827 категория продавца разрешена как `Картины`;
  это отдельное решение и не означает выполненное изменение карточки WB.
  Существующие паспорта пятнадцати картин генератора и их корпоративные связи
  нельзя создавать заново: требуется только точная перепроверка действующих
  записей и хешей. Перепроверка подтвердила `15` Product / `15` Passport / `90`
  SKU и рабочий базис названий, сюжетов и SEO `v1` для остальных четырнадцати
  картин. Этот базис относится к картине в целом и не является готовыми
  отдельными коммерческими паспортами её размеров. По КИ1042 подтверждён более
  узкий copy-пакет, но
  отдельные точные сюжет, SEO-фразы и SEO-описание не найдены. Некоторые старые
  Application/Registry Create валидаторы ссылаются на прежние хеши кода или
  решения; сами Registry, Product Data, Approval-пакеты и бизнес-копия не
  потеряны. Любое подтверждение полного SEO КИ1042 и обновление квитанций
  требуют отдельного решения владельца.
  КИ827 не входит в эту пятнадцатикартинную матрицу. Временные формулировки
  КИ347 для ответа покупателю не являются проектным паспортом, а группа КИ347
  не назначена. См.
  `decisions/2026-08-30-russian-documents-ki827-category-and-existing-passports-recheck.md`.
- Владелец подтвердил обязательную размерную индивидуальность коммерческого
  слоя. Каждый точный артикул продавца одной картины должен получить своё
  наименование, описание, SEO-набор, правдивое сочетание адаптивных
  характеристик, отдельную группу и отдельно подобранных соседей того же
  размера. Полные копии между размерами запрещены; одинаковые подтверждённые
  факты при этом сохраняются и не искажаются. Текущие корпоративные записи
  остаются `15` Product / `15` Passport / `90` SKU, но полностью принятых
  размерных коммерческих паспортов сейчас `0/90`. Рабочая copy-версия `v1`
  сохранена как базис и историческое основание, а не как завершённый
  размерный слой. Новый read-only валидатор отклоняет одинаковые SEO,
  адаптивные характеристики, группы и наборы соседей между размерами.
  Для картины в целом собирается полный доказательный SEO-пул без жёсткого
  верхнего ограничения, обычно `30–60` релевантных запросов. Для каждого
  точного размерного артикула из него выбирается активный набор `20–30`
  запросов; обычный ориентир резерва — `10–20`, а запрещённые запросы хранятся
  отдельно без числовой нормы. Набор нельзя добивать нерелевантными фразами и
  нельзя целиком загружать в WB как список ключей. Полная релевантность,
  распределение между активным набором, резервом и запретами остаются ручным
  содержательным этапом.
  Для каждой размерной группы установлен целевой размер `28` позиций и
  жёсткий максимум `30`, включая сам проверяемый артикул; меньшая группа
  допустима, если релевантных соседей недостаточно, а превышение `30`
  блокирует приёмку. Для описаний подтверждено общее пояснение: при галерейной
  натяжке изображение продолжается на боковых сторонах картины, а холст
  закрепляется с обратной стороны подрамника; этот объективный факт может
  повторяться между размерами. Восстановлена обязательная накопительная цепочка
  Manifest `v1.17` / Knowledge Index `v1.11` / Production Rules
  `v1.8 → v1.9 → v1.10 → v1.11` / SEO Standard `v1.3 → v1.4 → v1.5` /
  Card QA `v1.4 → v1.5 → v1.6 → v1.7`. Четыре адаптивных поля должны
  содержать ровно по `3` правдивых значения: `Наименование картины`,
  `Назначение подарка`, `Повод` и `Особенности картины`. Три варианта названия
  дополнительно требуют
  ручной проверки поискового обоснования; описательная фраза без измерений не
  становится подтверждённым запросом только из-за заполнения поля.
  Для особенностей `с креплением` обязательно во всех позициях как внутренний
  фильтр HOLSTORY; ещё два значения выбираются из утверждённого правдивого
  словаря. `Высокая детализация изображения` подтверждена владельцем для всех
  позиций; `на подрамнике` и `на деревянном подрамнике` разрешены как разные
  варианты написания, но не могут использоваться вместе. Смысловые дубли
  `Галерейная натяжка` / `Изображение продолжается по бокам` также не ставятся
  в один паспорт.
  Валидатор версии `1.6` также проверяет предел полного наименования `60`,
  ровно три разных значения `Наименование картины`, одно значение `Рисунок
  картины`, словари подарка/повода, стандартные факты и ссылки на правила.
  Полная релевантность SEO, поисковое обоснование трёх названий и баланс всего
  каталога остаются ручным этапом.
  Полный owner-confirmed блок группировки теперь накопительно активирован без
  изменения решения 30.08.2026. Одна группа содержит один seller type, один
  точный размер/формат и одну ориентацию; `КИ`/`КИД`/`КТ`/`КИП` и
  square/vertical/horizontal не смешиваются. Каждый eligible SKU входит ровно
  в одну группу, canonical Artwork не повторяется, а каждая пара участников
  требует подтверждения search intent и visual subject без транзитивного
  моста. Цель `28` остаётся метрикой, максимум `30` блокирующий; меньшая группа
  требует причины, завершённого candidate review, no filler и balance review
  без необоснованных хвостов `1–2`.
  Валидатор размерного пакета обновлён до `1.5` и по-прежнему честно не
  выполняет whole-catalog QA. Добавлен отдельный read-only catalog validator
  `pipeline/validate_catalog_grouping_v1.py` версии `1.0`. Он проверяет только
  formal hash/schema/internal consistency переданных manifest и внешнего
  source-receipt schema contract. Разрешённое расширение действующего
  fail-closed scanner выполнено: создан канонический доверенный receipt
  `pipeline/catalog_source_receipt_selected_90_v1.json` для точной принятой
  матрицы `15` Artwork / `90` SKU. Scanner сверил `16` upload-книг / `26 055`
  строк и `10` поздних WB-книг / `27 388` строк, проверил полный закрытый набор,
  layout, textual identities, глобальные дубли и повторное совпадение bytes;
  все `90/90` выбранных SKU имеют exact Seller/WB/barcode identity.
  Orientation взята только из pinned `confirmed_formats` матрицы, а не из
  порядка сторон: порядок сторон exact size не определяет vertical/horizontal.
  Для полного upload-плана нет отдельного orientation evidence каждого
  non-square SKU и нет решения о едином eligible scope. Реальный
  catalog manifest, группы, соседи, pairwise evidence и owner-review не
  созданы, поэтому catalog PASS не выполнялся и остаётся блокером. См.
  `decisions/2026-08-30-size-specific-passports-seo-groups-neighbors.md` и
  `decisions/2026-09-01-grouping-rules-continuity-and-catalog-validator.md`,
  `decisions/2026-09-02-trusted-catalog-source-receipt-selected-90.md`,
  `pipeline/validate_size_specific_commercial_passports_v1.py`.
  Версия `1.5` принимает только стандартные интерьерные картины `КИ`; `КИД`,
  `КТ`, `КИП` и другие ветки остаются fail-closed до утверждения их точных
  категорий и схем характеристик.
- The current chat's confirmed marketplace conclusions are now durable. Beauty
  and infographic are co-equal with product truth: the card must attract,
  explain and still show the complete believable rectangular painting. The
  public snapshot found `117` Holstory positions (`67` КИ, `50` КТ) and the
  competitor customer-voice sample found size, colour, mounting and material
  as the dominant unanswered questions. The first controlled redesign remains
  `КИ1042(28х35)` slides `01`, `02` and `06`; no render is authorized. See
  `decisions/2026-08-26-marketplace-visual-customer-voice-working-principles.md`.
- The underscore-named legacy workspace remains correctly quarantined and
  unused at its exact `33,928`-file receipt state. The similarly named
  space-named retained raw/source workspace is distinct and must not be
  deleted. No external physical-disk copy was available, so permanent deletion
  was not performed and remains prohibited. The owner requested the separate
  source task about controlled legacy-workspace retirement be archived after
  durable extraction. That source task is now archived. This main coordination
  task remains active and must not be archived under that instruction. See
  `decisions/2026-08-26-legacy-workspace-retirement-and-chat-archive.md`.
- The owner-confirmed user-facing brand spelling is `Holstory`. The extracted
  WB-template lesson is that a locally valid Excel-resaved workbook may still
  be rejected when internal Wildberries template parts change. A later
  eight-position workbook that preserved the accepted template structure was
  confirmed accepted; its former task-output path is no longer present, so the
  record is process evidence rather than an active source file. See
  `decisions/2026-08-26-holstory-brand-and-wb-template-handling.md`.
- The current owner-confirmed Desktop location of the exact 16 upload-catalog
  workbooks is
  `<USERPROFILE>/Desktop/Все картины/Шаблон товаров в магазине оригинал`.
  Every filename, byte count and SHA-256 matches the accepted 16-file identity
  set in `pipeline/recovered_upload_and_photobank_documents_v1.json`; the
  former direct-child paths under `<USERPROFILE>/Desktop/Все картины` are
  absent. The preserved legacy-vault package remains valid independent
  preservation evidence. Historical output workbooks were not rewritten. See
  `pipeline/upload_catalog_desktop_relocation_receipt_20260826_v1.json` and
  `decisions/2026-08-26-upload-catalog-desktop-relocation.md`.
- The owner replaced the earlier partial WB export with the later exact
  ten-workbook set `WB_STORE_EXPORT_2026-08-26_07-50`. It is registered as v3
  of the same recovered-source chain; v1/v2 remain unchanged history. The set
  contains `27,388` unique complete seller/WB/barcode identities with zero
  duplicates or conflicts. Its seven painting files contain `26,593` rows
  and cover all `26,055/26,055` planned upload positions: `25,081` exact
  plus `974` unique symbol-equivalent matches, zero missing and zero
  ambiguous. The `538` additional painting rows are all `КТ` and do not
  create products in the current plan. The selected 15-artwork matrix now has
  `90/90` exact complete pairs without rewriting its historical `14/90`
  baseline. The adapter reads full openpyxl workbook contents so stale internal
  dimensions cannot truncate a 5,000-row file at 1,000.
  Management-source fields are registered under the owner's approved boundary;
  only seller article, WB article and barcode are currently consumed. `КИЗ`
  and `Цена` remain supplied by the exact upload catalogs, and price is dated
  to its workbook. New nonidentity values are not written to Product Data or
  Approved Registry. The owner confirmed `Высота предмета = 1 см` and
  `Высота упаковки = 2 см`; the original upload catalogs contain both values
  in all `26,055/26,055` planned rows. The late export agrees on package height
  but conflicts on item height in `981` planned rows (`976` contain `44`, `5`
  contain `40`), and those conflicting late values must not be bound. See
  `pipeline/recovered_upload_and_photobank_documents_v3.json` and
  `decisions/2026-08-27-late-wb-store-export-source-set.md`.
- The `v3` local candidate is technically complete at `240/240`, but the owner
  rejected its visual design. It shows circles, ovals and aperture-driven
  compositions where complete rectangular paintings must be visible.
- `v3` and the equivalent Stage-15 compositions are not visually accepted and
  must not be published. The earlier internal visual-QA records remain
  historical technical evidence only; they are not owner approval.
- The next safe step is not another 240-file run. First redesign and obtain
  owner approval for slides `01`, `02` and `06-28x35` of
  `КИ1042(28х35)`, then expand in controlled stages.
- Complete transfer instructions are in
  `NEXT_CHAT_VISUAL_REDESIGN_HANDOFF_2026-08-24.md`; the governing later
  decision is
  `decisions/2026-08-24-local-release-candidate-v3-visual-design-rejected.md`.
- The owner has since replaced artwork files and confirmed a new active
  photobank lookup order. Search under
  `<USERPROFILE>/Desktop/Все картины/фото банк` first in
  `РЕДАКТИРОВАННЫЕ`, then only if no exact full-key match exists in
  `НЕРЕДАКТИРОВАННЫЕ`. The former six-folder first tier is inactive. Existing
  R2 source receipts and authority remain historical for their old exact
  hashes; current files require a new audit and hash binding before pixel use.
- The owner-authorized Desktop photobank repair, the later `КИ2457` /
  `КИ2459` ownership resolution and the 13-artwork recovery are complete. The
  active bank now contains `7,529` files / `7,497` images /
  `36,859,731,426` bytes; the read-only backup
  at `<USERPROFILE>/Desktop/Картины интерьерные` remains unchanged at `9,974`
  files / `9,942` images / `58,454,514,892` bytes. The controlled history is
  `7,318` files after the over-broad cleanup, `7,492` after `174` approved
  restorations, `7,486` after retaining PNG and removing six lower-quality
  JPEG conflicts, `7,517` after `31` approved copies plus two renames, and
  `7,516` after resolving the last duplicated identity, followed by `7,529`
  after the 13 owner-approved copies. The backup's original
  `2457.jpg` and `2459.jpg` are byte-identical, while the independently named
  enhanced `2457` is the same artwork at `5000x5000`; all ten WB size cards for
  the pair have no published image. The owner therefore assigned this artwork
  to `КИ2457` and left `КИ2459` missing. The enhanced file now occupies the
  typed square path as `2457.png` with its true PNG extension and SHA-256
  `631409ae300a8637d6240352355ef344c55ddbaa2ea00921d52f3b6dd83ba75b`;
  the misassigned active `2459.jpg` is removed. All other `7,515` active-bank
  files retained path, size and mtime during that ownership correction. The
  later recovery copied four rectangular КИ (`405`, `426`, `1881`, `1959`)
  and nine square КИ (`185`, `257`, `274`, `289`, `674`, `1326`, `2103`,
  `2115`, `2616`) into their typed folders without overwriting any existing
  file. All 13 destination hashes match their owner-approved sources. Final
  reconciled coverage is `4,396` found, `0` conflict and `255` missing artwork
  keys; SKU coverage is `24,538` found, `0` conflict and `1,517` missing. The
  one residual mechanical `AMBIGUOUS` label is rectangular `КИ1717`: its
  untyped candidate is byte-identical to the already-present square `КИ1717`,
  so it does not establish the missing rectangular artwork. The existing
  audit workbook remains historical pre-copy evidence and was not overwritten;
  its auditor was rerun in read-only `analyze-only` mode. No render, preview,
  source-workbook, Approved Registry or Product Data change occurred.
- The owner-authorized old-photobank duplicate cleanup is complete. SHA-256
  verification removed `9,818` byte-identical files (`54.06 GiB`) only from
  `<USERPROFILE>/Downloads/Картины интерьерные (2)` while preserving all
  `9,974` active photobank files. The old copy retains `115` non-duplicates
  (`174.88 MiB`) for separate review; deletion failures were zero. Exact
  evidence is `pipeline/old_photobank_duplicate_cleanup_manifest_v1.json`.
- The owner-authorized temporary-storage cleanup is complete for Windows temp,
  Codex `.tmp`, and Codex `.sandbox-bin`. Approximately `0.83 GiB` was removed;
  only `12` locked files totalling `18.68 MiB` remain. Project files and Codex
  chats were untouched. The separately requested `1.6 GiB` rejected-raster
  purge is not executed because those files are OneDrive-backed and explicit
  acknowledgement of synchronized cloud deletion is still required.
- The retirement audit and no-delete preservation run for the former
  `<USERPROFILE>/OneDrive/Документы/HMOS_RAW HMOS_SORTED` workspace are
  complete. Its full receipt baseline of `33,919` files / `6,947,515,583`
  bytes is preserved in the quarantine target described below.
  SHA-256 comparison of non-Git content found `3.05 GiB` of exact duplicates
  and `0.95 GiB` unique against the three retained HMOS roots; another
  `2.47 GiB` is root/nested Git metadata. The controlled run copied and then
  independently reverified all `4,217` unique non-Git files
  (`1,019,482,117` bytes), created an exact `13,015`-file duplicate manifest
  without deleting from it, and verified a `79,275,059`-byte Git bundle
  containing all three old local branch heads. The private preservation package
  contains `4,222` files / `1,104,833,052` bytes, including the ten required
  external evidence files and the unique raw recovery archive. The current
  locator overlay rebinds all eleven required external artifacts. Exact evidence
  is `pipeline/legacy_workspace_preservation_receipt_20260825_v1.json`. Any
  actual OneDrive deletion remains a separate blocked action requiring direct
  owner approval.
- The preservation control records were committed and pushed to the private
  origin at commit `eeb5235`; the local source-stage configuration remained
  untracked. A second complete package now exists outside OneDrive at
  `<USERPROFILE>/HOLSTORY_OFFLINE_BACKUP/2026-08-25/legacy_workspace_retirement_preservation_v1`.
  Its `4,217/4,217` unique files and five package control files passed SHA-256
  verification, and its Git bundle is complete. The package is outside
  OneDrive but on the same physical `C:` disk, so an external-disk copy is
  still preferred before permanent deletion. The earlier blocked rename
  attempt remains preserved unchanged in
  `pipeline/legacy_workspace_offline_backup_receipt_20260825_v1.json`.
  After the Codex handles were released, Windows completed the exact atomic
  sibling-directory rename without a force-close or per-file move. The former
  path is absent; the quarantine target contains `33,928` files /
  `6,992,872,744` bytes. A full reconciliation found every baseline file with
  no missing path or length mismatch, plus nine later-created files /
  `45,357,161` bytes whose timestamps fall after the old receipt and before
  the completed rename. Both preservation packages remain present at `4,222`
  files / `1,104,833,052` bytes each. No file was deleted. Exact current
  evidence is
  `pipeline/legacy_workspace_quarantine_rename_receipt_20260825_v1.json`.
- The continuity-memory compatibility correction is complete without
  normalizing historical decision formats or business facts. Historical v1
  remains byte-exact and still reports
  `CM004_DECISION_INDEX_INVALID` on the current memory. Current v2 first passed
  all `109` pre-existing decisions and now passes the complete indexed set of
  `110` after the correction decision itself was recorded. It accepts exactly
  the six approved statuses, keeps all prior fail-closed safety and authority
  checks, and has no write/repair/Git/renderer/network/browser/OCR/WB/Release
  surface. Exactly six personal absolute-path occurrences in the four approved
  active documents were replaced with `<USERPROFILE>` equivalents. No H1,
  status, or business fact in a historical decision was normalized; the only
  old-decision edits were four of those authorized path-token replacements.
  The combined v1/v2 suite passes `28/28`, AST parsing passes `4/4`, and final
  changed-file/diff hygiene is clean. See
  `decisions/2026-08-29-continuity-memory-validator-v2.md` and
  `stabilization/CONTINUITY_MEMORY_VALIDATOR_V2_2026-08-29.md`.

## Confirmed scope

- 15 selected artworks are assigned to three accepted Group Profiles; see `decisions/2026-08-09-group-profile-system.md`.
- The currently verified batch contains only vertical products.
- Each artwork has six verified vertical size records, producing 90 artwork-size records.
- Each artwork-format has 16 Media Master assets: 10 shared cards plus six size-specific versions of slide 06.
- Each SKU release package must contain exactly 11 cards: the 10 shared cards for the same artwork and format plus the one slide 06 for its exact size.
- Current matrix scope: 240 Media Master assets.
- The byte-exact accepted matrix baseline remains historical evidence at
  `14/90` exact WB matches and `76/90` unassigned. The current registered
  late WB source supplies exact complete identities for `90/90` selected
  variants without rewriting that accepted matrix.
- The recovered mass-upload and photobank documents are now durably indexed in
  `pipeline/recovered_upload_and_photobank_documents_v1.json` and governed by
  `decisions/2026-08-22-recovered-upload-and-photobank-documents.md`. The
  preserved upload package contains `16` workbooks / `26,055` exact
  seller-article rows. The full freeze audit covers those `26,055` SKU rows and
  `4,651` unique Artwork keys; its exact current bytes record `393` frozen
  Artwork keys affecting `2,235` SKU rows. The tracked index stores portable
  locations plus size/SHA-256 identities only; no private workbook was copied
  into Git or modified.
- The user-confirmed first pilot is exactly Artwork `1042` at `28 x 35 cm`.
  One size is selected and the other five accepted sizes remain
  `BLOCKED_NOT_SELECTED_FOR_PILOT`; the six-size contract is unchanged.
- The user directly confirms the right to use Artwork `1042` in HOLSTORY
  cards. This removes only the rights/provenance-pending blocker for that exact
  Artwork; content review and visual QA remain unapproved.
- One exact flat `4000 x 5000` RGB8 master for Artwork `1042` is now accepted
  for local preparation. A deterministic no-resample process created the full
  accepted six-size set in dedicated marked local roots. Exact ignored shared,
  per-size, and product-data bindings are populated, and both no-write source
  preflights pass. This closes the missing-source-set blocker only; source
  locator content/provenance/visual flags and every execution/Release flag
  remain false.
- The user directly authorized and the project completed the first local
  watermarked Preview for Artwork `1042` at `28 x 35 cm`. The exact `10+1`
  selection produced `11` desktop JPGs, `11` master PNGs, and `11` mobile JPGs
  at each of `320/375/430` px. The consumed receipt records zero WB, Release,
  and push actions. This is a completed one-run exception only; the ordinary
  generator entry and every other Artwork/size/batch path remained locked.
- Offline follow-up now corrects the six pilot warning causes without a second
  render: missing Hero fields use the already configured always-draw fallback
  copy; preserved mobile layouts no longer report overlap for semantic zones
  that were not drawn; slide `05` and `10` text zones are moved inside their
  safe regions; and contact-sheet/report expectations are limited to the
  explicitly selected outputs. Synthetic checks and the full generator suite
  pass. The later separately authorized second Preview rendered those fixes:
  all `11` selected outputs exist, raster warnings are zero, and mobile set
  rhythm passes. Final visual/Release approval is still not granted.
- The later direct authorization for local source preparation now closes the
  missing local-source preparation gap for the complete accepted matrix. All
  `15` flat Artwork sources were visually reviewed and byte-pinned; `15` clean
  shared masters and `90` deterministic exact-aspect size records are
  prepared. All `45/45` shared/six-size/routing preflights pass with the fixed
  `7 + 6 + 3` partition. The tracked path-free receipt is
  `pipeline/all_15_local_source_preparation_receipt_v1.json`, and the pure
  preparation chain is `SOURCE_PREP_1 -> PROFILE_PREP_5 -> MATRIX_PREP_15`.
  This records technical local preparation only. All-15 usage-rights and
  technical provenance approval, composed visual QA, and every new Preview,
  render, WB, Release, and push flag remain false.
- The historical 2026-08-22 full-key and photobank-priority decision changed
  the execution meaning of that preparation without deleting its history. An
  Artwork is now identified only by `seller type + shape family + number`, and
  its then-current source search used the six named primary folders first,
  then `РЕДАКТИРОВАННЫЕ`, then `НЕРЕДАКТИРОВАННЫЕ`. All `15` selected
  `КИ|RECT|<number>` keys are absent from the exact `393`-key freeze list and
  each has one first-tier candidate. The comparison found that only `6/15`
  historical source hashes matched those candidates. The other exact `9` have
  now been decoded once under direct user authority and rebuilt into new clean
  shared masters plus `54` deterministic six-size variants. The originals and
  the old controlled roots were not modified. The current path-free receipt is
  `pipeline/all_15_local_source_preparation_receipt_v2.json`; all `15` current
  source hashes now match their exact first-tier candidates and all `45/45`
  shared/six-size/routing preflights pass. The old receipt remains historical.
  No card Preview/render, fast worker, WB, Release, publication, or push ran.
  The later exact direct rebind now accepts the nine new key/hash records.
  Together with the six unchanged records, source-use authority for that old
  exact byte set was ready for `15/15` under
  `pipeline/all_15_source_use_authority_v2.json`. Technical signatures remain
  `0/15`, external license audit remains false, and every execution/output flag
  remains false. The frozen validation reports source authority `15/15`,
  `PASS_NO_DECODE_NO_RENDER`, outputs unwritten, and execution locked. Fresh
  safe verification passes `664/664 + 100/100 + 19/19`, and continuity returns
  `PASS_NO_WRITE`.
- The actual immutable all-15 parent plan now passes exact path-free stage
  projections for `1`, `5`, and `15` Artworks. Their `16/80/240` routes and
  independent commitments are tracked in
  `pipeline/all_15_batch_stage_projection_v1.json`. This closes only the
  no-I/O/no-decode stage-selection handoff; all execution and Release flags
  remain false. Fresh safe verification passes `622/622 + 77/77 + 19/19`, the
  official continuity validator returns `PASS_NO_WRITE`, and the frozen runtime
  repeats the all-15 `PASS_NO_DECODE_NO_RENDER` validation with no output.
- The same frozen no-write envelope reports generator-stage Registry readiness
  `READY` for exact Artwork `1042`. The current R2 product carries the approved
  `PROD-000002`, `PASS-000002`, six SKU IDs and six Variant Codes; exact full
  seller articles, readable sizes, Registry rows and identical Package Contents
  verify at `6/6`. Registration is `COMPLETED`. After the later remaining-14
  Create, the corporate Registry is complete for `15/15`. The later exact
  configuration-only transaction binds the remaining 14 chains, so
  Registry-to-stage binding is now `15/15`. The pilot result remains
  `pipeline/artwork_1042_production_registry_readiness_v3.json`; v1, the old
  non-registering request, and v2 remain historical pre-Create/pre-binding
  evidence. No Registry workbook or source/output byte was changed by the
  no-render validation.
- The separately authorized third local Preview for Artwork `1042` at
  `28 x 35 cm` completed exactly once. It produced `11` desktop cards, `11`
  master PNGs, and `11` mobile cards at each of `320/375/430` px, with fast
  workers false and zero WB, Release, and push actions. Manual inspection of
  all desktop and all `320 px` cards closes the former Hero, Interior, Details,
  and clipped-watermark findings in the exact R3 bytes. Slides `07/08`
  correctly remain Registry placeholders. Those immutable R3 bytes retain one
  historical blocker on
  `06-28x35`: stale baked copy is still visible, a large orphaned heading
  fragment remains, the new status overlaps the size cards, and article-like
  labels appear without verified SKU identities. The path-free result is
  `pipeline/artwork_1042_third_preview_visual_qa_v1.json`; it is not rewritten
  by the later activation.
- The exact slide-`06` correction is now active without running the generator.
  Its `1086 x 1448` RGB8 ImageGen background contains no
  baked text or size-card panels and is byte-pinned at
  `0ea5aef8...72fcf`. A pure standard-library plan proves six non-overlapping
  exact-size cards, separated title/status regions, no identity fallback
  labels, and safe `320/375/430` coordinate projections. The active renderer
  consumes only the exact six-size geometry set and selected `06-WxH` binding.
  The original marketplace-copy decision permits one exact seller-article line
  on `06-28x35`. The later five-size no-render decision adds the other five
  exact Registry-backed seller-article lines to their matching `06-WxH`
  variants; it does not expose WB/SKU/Variant Code/barcode/lifecycle identity. The
  exact active digest is `371a39e9...45c446d`, and the path-free evidence is
  `pipeline/artwork_1042_size_slide_activation_v1.json`. Execution remains
  locked. The user granted one exact fourth corrected Preview through a new
  decision-hash-bound one-shot capability. It completed once and is consumed;
  every later or different run remains prohibited. The receipt records `11`
  desktop, `11` master, and `33` mobile cards with fast workers false and zero
  WB, Release, and push actions.
  Safe verification passes `657/657 + 86/86 + 19/19`, continuity returns
  `PASS_NO_WRITE`, and the frozen runtime repeats
  `PASS_NO_WRITE_CONFIG_VALIDATION` / `PASS_NO_DECODE_NO_RENDER`.
- The preceding requirement-by-requirement audit was
  `pipeline/hmos_mass_generator_completion_audit_v5.json`. The exact fifth
  one-shot Preview used
  the current Tier-One R2 Artwork `1042` source and completed once at
  `28 x 35 cm`: `11` desktop, `11` master and `33` mobile cards, with fast
  workers false and zero WB, Release and push actions. All `11` desktop and all
  `11` `320 px` cards were inspected. The current source, crop, shared-card
  routing and six-size layout are visually clean; no failed visual-layout slide
  remains. The exact path-free result is
  `pipeline/artwork_1042_current_r2_preview_visual_qa_v1.json`.
- Marketplace copy is now owner-confirmed and applied without render. Approved
  Registry and the direct decision support the exact seller article and four
  visible feature labels. A full search
  of `12` registered SEO workbooks found no individual SEO Passport for
  `КИ1042`. The preparation-only request
  `pipeline/artwork_1042_marketplace_copy_correction_request_v1.json` proposed
  `Городская улица`, the `51`-character selected-size WB name, the exact WB
  value `города и страны`, the exact selected seller article on slide `06`, and
  the neutral title `Подарок`; all were then directly confirmed. The active
  configuration applies those marketplace-copy values to KИ1042/28×35. A
  separate later no-render authority now supplies each of the other five
  `06-WxH` variants with its own exact seller-article line. No WB article or
  other identifier is invented.
- The pure copy-authority module is connected to the exact byte-pinned
  `USER_CONFIRMED` approval and revalidates Artwork, selected size, seller
  article, the `40`-value WB picture dictionary and all four feature facts.
  Every execution/output flag remains false. Exact application evidence is
  `pipeline/artwork_1042_marketplace_copy_application_v1.json`.
- The separately authorized sixth local Preview then consumed its one-shot
  capability and produced `11` desktop, `11` master and `33` mobile cards for
  exact Artwork `1042` / `28×35`. Fast workers were false and WB, Release,
  publication and push actions were zero. All `11` desktop and all `11`
  `320 px` cards were inspected; Hero was also inspected at `375/430 px`.
  Desktop composition and mobile slides `02`–`11` pass. Mobile slide `01`
  fails because its four confirmed feature labels overlap the Preview
  watermark band at all three widths. Exact evidence is
  `pipeline/artwork_1042_marketplace_copy_preview_visual_qa_v1.json`.
- The directly authorized mobile-only correction moves the same four confirmed
  Hero characteristics into a two-by-two grid above the Preview watermark at
  `320/375/430 px`; desktop composition and source crop are unchanged. The
  separately authorized seventh local Preview completed once for Artwork
  `1042` / `28×35`: `11` desktop, `11` master and `33` mobile cards, with fast
  workers false and zero WB, Release, publication and push actions. Targeted
  inspection passes mobile slide `01` at all three widths. A byte comparison
  against attempt `6` found exactly the intended three changed mobile-Hero
  files and `52` unchanged core files. Pilot current-source visual QA is now
  complete; exact evidence is
  `pipeline/artwork_1042_mobile_hero_corrected_preview_visual_qa_v1.json`.
- The recovered SEO documents remain durably indexed in unchanged
  `pipeline/recovered_seo_documents_v1.json`. The exact 2026-08-29 fifteen-card
  search-query pilot extends that same chain in
  `pipeline/recovered_seo_documents_v2.json`. Under the owner's direct rule,
  the recovered WB/MPSTATS/MarketGuru package and the new pilot are both active
  working analytics sources and must be used on an equal footing. Neither
  silently supersedes the other; original dates, periods, method, region and
  exact scope remain visible, and conflicts require explicit reconciliation.
  The pilot contains `15` owner cards, `45` direct-competitor rows and `25`
  query-gap rows. `10/15` selected cards were not found in the first `40`
  results for one exact query in Moscow on 2026-08-29; this is not evidence of
  global search absence. Internal WB impressions, CTR and conversion were not
  obtained, so all passport/SEO recommendations remain hypotheses. No source
  workbook was modified or copied into Git.
- The owner directly confirms the aggregate storefront context of
  approximately `500` ready cards with photographs; most created cards are
  still without photographs, and Wildberries marks most of the ready photo
  cards as illiquid. No exact per-WB-article illiquid export is registered, so
  this statement cannot be projected onto an individual card.
- The last pre-execution readiness record combines the source, Registry, approved copy
  configuration and corrected Preview evidence into one controlled
  `1 -> 5 -> 15` view. Source preparation and hash-bound source-use authority are
  ready for `15/15`; technical signature verification remains `0/15` as
  recorded evidence, not an independent blocker. Production Registry and exact
  Registry-to-stage binding are ready for `15/15`, and the frozen runtime now
  consumes that current aggregate together with manual visual readiness `1/15`.
  Marketplace copy is configured and the corrected pilot passes visual QA. The
  standard no-render source-stage validator and frozen runtime bundle pass the
  current Product Data/stage hashes at `15` Artworks / `240` routes with outputs
  unwritten. At that snapshot, ready stages remained `0/3`: stage `1` still required point-of-use
  source revalidation and separate execution authority; stages `5` and `15`
  additionally require batch visual QA. Exact stage sizes remain `1/5/15`
  Artworks and `16/80/240` routes. That immutable pre-execution receipt is
  `pipeline/controlled_1_5_15_readiness_v13.json`; `v1` through `v12` remain
  immutable historical states for their exact bound evidence. This remains a
  diagnostic traffic light only and grants no further Preview, WB, Release,
  publication, push or execution unlock.
- The later exact one-shot `SOURCE_PREP_1` execution for Artwork `1042` is now
  technically complete. The frozen runtime reverified the exact current source
  at point of use, decoded it and wrote exactly `16` watermarked `1200 x 1600`
  RGB PNG Media Masters: ten shared and six exact-size slide-`06` files. No
  desktop JPG, mobile derivative, contact sheet, batch report or cache was
  written; fast workers were false and WB, Release, publication and push were
  zero. All `16` files pass independent count/hash/image checks and were
  inspected at full resolution. The shared slides and all six selected-size
  highlights are visually intact. Those historical rendered bytes show the
  approved seller article only on `06-28x35`. The later no-render transaction
  now activates the other five exact Registry-backed lines in current
  configuration, but it does not rewrite the completed Stage-1 PNGs. Technical
  execution and the five-line configuration change are complete; current
  visual/content acceptance remains open until a separately authorized render
  is inspected. Exact Stage-1 evidence is
  `pipeline/artwork_1042_controlled_stage_1_execution_result_v1.json` and
  `pipeline/artwork_1042_controlled_stage_1_visual_qa_v1.json`. The rejected
  pre-render runtime-root attempt is preserved separately in
  `pipeline/artwork_1042_controlled_stage_1_failed_preparation_attempt_v1.json`;
  it decoded no pixels and created no Media Master. Readiness v13 is therefore
  an immutable pre-execution snapshot, not the current Stage-1 result. The
  exact executable bytes used for this run pass the full generator suite
  `684/684`; the corrected runtime-root recovery checks pass `62/62`.
- The Registry work that was missing after `КИ1042` was prepared as one exact
  no-write requirements record:
  `pipeline/unregistered_14_registry_preparation_v1.json`. It binds the
  accepted matrix and current stage order to `14` additional Products, `14`
  Passports, `84` SKU rows, `84` Variant Codes and `112` corporate
  identifiers. All `84` exact seller articles are present; `13` existing WB
  article/barcode pairs were preserved and `71` missing WB identities were not
  invented. The preparation remains immutable pre-Create evidence.
  Common production authority already covers gallery wrap, moisture-resistant
  surface, exact `1 cm` depth and the approved rear construction. It does not
  silently transfer `КИ1042`'s brand/category assignment, internal-name
  pattern, synthetic/polyester canvas, digital printing, country, Package
  Contents or Collection to the other `14`; the later direct decision now
  supplies that exact authority. The preparation itself allocated no identifier
  and granted no execution, Preview, WB, Release, publication or push authority.
- The active Registry workbook and Registration Definition v1.1 were then
  inspected read-only. Collection, material, Package Contents, country,
  storage, manufacturer, color and execution are optional when unavailable;
  they need not be invented merely to create the corporate chains. Brand,
  category, internal name and a stable base description remain mandatory.
  The exact next-ID candidates were reduced to a no-reservation request in
  `pipeline/remaining_14_registry_create_request_v1.json`: `PROD-000003`–
  `PROD-000016`, `PASS-000003`–`PASS-000016`, `SKU-000007`–`SKU-000090`, and
  Product-local `VAR-0001`–`VAR-0006`. The four stage-5 Artworks come first.
  All candidates remain `NOT_RESERVED`; any Registry-byte drift invalidates
  them. The request preserves `13` existing WB article/barcode pairs, leaves
  `71` absent pairs unassigned, and contains the minimal exact owner
  confirmation needed before an official Create event. It is now immutable,
  consumed prewrite evidence; its old Registry hash is preserved in the
  recoverable before-copy rather than treated as the current workbook.
- The future remaining-14 workbook operation is now also modelled before any
  write in
  `pipeline/remaining_14_registry_transaction_projection_v1.json`. It projects
  one append-only local transaction from `2/2/6` to `16/16/90`
  Product/Passport/SKU rows, `10` to `122` corporate ledger rows, `12` to
  `138` change-history rows, and `6` to `90` assigned Product-local Variant
  Codes. The exact append ranges, identifier/event ranges and seven mandatory
  prewrite gates are fixed. Verification returns
  `PASS_LOCKED_TRANSACTION_PROJECTION_NO_WRITE`; it remains immutable historical
  evidence of the exact transaction that was later authorized and completed.
- The exact row-level transaction draft is now generated in memory by
  `pipeline/remaining_14_registry_transaction_draft_v1.py`. It builds the
  projected `14` Product rows, `14` Passport rows, `84` SKU rows, `112` ledger
  skeletons and `126` change-history skeletons, with all Product/Passport/SKU,
  seller-article, size and Product-local Variant Code links rechecked. The
  existing `13` WB article/barcode pairs remain paired and the other `71`
  remain empty. Every authorization-dependent date, change basis, source
  evidence and authorization reference is deliberately `null`; candidate
  identifiers remain unreserved and no workbook API is available to the
  module. Its result is historical
  `PASS_DRAFT_ROWS_LOCKED_NO_WRITE_NO_RESERVATION`; the official result supersedes
  only its no-write state, not its evidence.
- A separate ImageGen R2 candidate now addresses slide `03`'s round-product
  illusion by replacing photorealistic rooms and furniture with four flat
  editorial material panels and four flush crop apertures. Exact candidate
  facts are recorded in `pipeline/slide03_flat_editorial_candidate_r2_v1.json`.
  Its exact bytes are now the active slide `03` template under the separately
  approved correction request. The replacement proves geometry neutrality
  only; no Preview or composed visual-QA pass was run.
- The five accepted manual findings were first bound into one exact no-render
  request: `pipeline/artwork_1042_visual_correction_request_v1.json`. It binds
  `Название уточняется` for slide `01`, the exact flat editorial slide `03` R2
  candidate, `Детали` for slide `05`, claim-free/larger semantic copy for slide
  `06`, and later verification of the already-implemented wrapped watermark.
  The user later approved the exact request. Slide `01/03/05` certificate
  digests, the slide `03` template, and slide `06` semantic configuration are
  now active. The exact result is
  `pipeline/artwork_1042_visual_corrections_applied_v1.json`. The later third
  Preview tested these changes; its manual result remained blocked only by the
  slide `06` composition defect recorded above. The later 2026-08-22 decision
  supersedes only that active slide-`06` implementation with the exact
  text-free contract; it does not alter the historical Preview result.
  Fresh safe verification passes `649/649 + 77/77 + 19/19`; continuity returns
  `PASS_NO_WRITE`, and the frozen runtime passes ordinary no-write validation.
  The external ignored `stage15.local.json` was re-located at its exact
  accepted SHA-256. The frozen all-15 validation was repeated successfully:
  `15` Artworks / `240` routes / `PASS_NO_DECODE_NO_RENDER`, with
  `outputs_written=false` and `execution_unlocked=false`.
- The prior receipt's exact 15 source hashes were independently re-found in the
  selected local bank and inspected by a path-redacted JPEG/PNG provenance
  preflight. All 15 prior containers passed, but none carried an embedded
  C2PA/JUMBF manifest; that observation is historical for the nine changed
  hashes. The later direct user decision supplies current source-use authority
  for all exact 15 R2 records without claiming a digital signature or external
  license audit. Artwork `2008` is valid PNG bytes under a `.jpg` source filename;
  its clean prepared shared master remains a correctly named PNG. This is a
  technical observation and user authority still grant no render or Release.
- A separate immutable generator source-integration preparation now binds each
  of the `16` path-free source-routing entries to its transported
  geometry-policy fingerprint and provides a strict shared-byte point-of-use
  reader. Independent policy recomputation remains required. Synthetic
  hostile tests cover source changes, plan/policy/output mutation, and
  serialization. The user-authorized core now imports this module and
  `process_artwork` purely revalidates an exact in-memory plan against freshly
  derived geometry and policy inputs before the closed execution lock. The
  ordinary entry does not call the point-of-use reader or enable the
  integration object's execution flags. The later exact second-Preview
  capability is the only consumed exception: it revalidated the plan again and
  passed the returned shared bytes to the in-memory decoder.
- The exact ignored all-15 stage index now passes the tracked batch source-stage
  preflight: `15` Artworks produce `240` path-free routes (`105` shared, `90`
  exact-size evidence, `45` source-independent) under aggregate digest
  `7113f9dc...db534`. This proves the standalone batch selection and locator
  mapping. The later locked validation entry now exact-selects Artwork `1042`
  from that plan and passes only its recomputed 16-output integration through
  `process_artwork`'s no-render branch;
  The second and third exact Artwork `1042` Previews later consumed separately
  authorized one-shot routes. The third run is now the latest evidence;
  The exact fourth corrected Preview later consumed its separate one-shot
  route and closed the slide-`06` visual-layout finding. Any fifth/different
  Preview, WB, Release, and push remain unauthorized.
- The user-authorized core change now adds an exact
  `--source-stage-index` validation entry. It is accepted only with
  `--validate-config-only`, after the execution lock, and rejects fast workers,
  Release mode, filters, OCR, debug, baseline approval, and every render-like
  option. It also requires the exact tracked base visual/project/runtime bundle
  with no overlay or second product catalog. This closes core parser selection
  for no-write validation only. It now constructs and passes an exact plan for
  Artwork `1042` only through `process_artwork`'s pure validation branch before
  returning. The other fourteen Artworks, decode, render, Preview, WB, Release,
  and push remain disconnected or false.
  The later user-authorized frozen-runtime change now forwards only the exact
  `--validate-config-only --source-stage-index` envelope after full bundle,
  manifest, tree, interpreter, and module-origin verification. One live
  no-write validation passed for all `15` Artworks and `240` routes with
  `PASS_NO_DECODE_NO_RENDER`; execution stayed locked and outputs remained
  unwritten. A later live run through the same frozen launcher also passed the
  exact Artwork `1042` plan through the locked process validator. It performed
  no source-pixel read, decode, render, Preview, WB, Release, publication, or
  push.
- An isolated local install of `opencv-python-headless==4.14.0.94` from the
  official PyPI index, followed only by import/API and synthetic no-render
  smoke, passed in a versioned target outside the repository and OneDrive.
  Isolated OpenCV reports `4.14.0`; the base Python remains `cv2`-absent with
  NumPy `2.3.5` unchanged.
- Phase 24 has integrated only a locked one-SKU content-inspection ticket
  contract and coordinator; no production or real-source ticket was prepared.
  Current status is
  `SYNTHETIC_ONLY_BLOCKED_PENDING_APPCONTAINER_BUNDLE_AND_USER_UNLOCK`; no real
  source was decoded and content review remains false.
- The user directly authorized the narrow local Phase 25 AppContainer/bundle
  construction and synthetic-test scope. Official pins are verified for
  normal-GIL CPython `3.13.15` x64 embeddable, NumPy `2.3.5` cp313 x64, and
  headless OpenCV `4.14.0.94` ABI3 x64. Current state remains
  `PREPARATION_ONLY_NO_NATIVE_EXECUTION` /
  `AUTHORIZED_NOT_YET_EXECUTED`: no artifact acquisition, extracted bundle,
  final external manifest/SBOM, created profile, native synthetic decode, or
  native negative-test result is accepted.
- Phase 26 adds only a hard-locked operational-contract preparation derived
  from canonical Phase 25 commit
  `d508e83fcd368a9c4f566a2ab3ad80854d08e359`. R1 is rejected superseded
  evidence after review `P0/P1/P2 = 0/0/3`. R2 fixed those isolated findings
  but is superseded for four canonical-integration blockers. Frozen R3 passes
  independent preparation review `P0/P1/P2 = 0/0/0`, but is superseded solely
  for a staged nonsemantic extra final LF in `native_backend.py`. R4 removes
  exactly that LF (`1958` bytes; SHA-256 `f59a202...`), keeps the other `16/17`
  payload files unchanged, and is integrated locally by this atomic commit.
  Immutable R4 contains `17` marker-bound files / `73853` bytes with content
  marker `9fc...`, manifest `8905...`, and freeze record `d23e...`; focused
  tests passed `46/46`, AST parsing `15/15`, independent review
  `P0/P1/P2 = 0/0/0`, and staged code mapping is exact `17/17`. This integration is not
  operational readiness, and no push was performed.
  Every native, network, filesystem-mutation, profile, ACL, process,
  extraction, worker, and real/private-input gate stays false.
- Phase 27 adds only the canonical pure supervisor/WAL preparation package
  `generator.runtime.phase27_supervisor_wal`. R1/R2/R3 are rejected historical
  evidence; R4 passed semantic/security review but is superseded solely for
  canonical mapping. Frozen R5 keeps all 16 runtime Python files byte-identical
  to R4, contains `23` marker-bound files / `81292` bytes and `25` package
  files / `85157` bytes, and passes focused `42/42`, AST `21/21`, independent
  review `P0/P1/P2 = 0/0/0`, and canonical safe suites
  `412/412 + 77/77 + 19/19 = 508/508`. It is integrated by this atomic local
  commit; no push occurred. Phase 25 remains
  `AUTHORIZED_NOT_YET_EXECUTED`.
- The user has now directly supplied the separate Phase 28 operational
  authorization for the bounded synthetic scope. This closes permission only,
  not technical readiness: Stage A must first observe and bind the exact
  official artifacts without extraction or native execution; Stage B must
  implement and independently review the operational backend and measured
  limits; only then may the final synthetic no-real-image batch run. No Phase 28
  network, native, profile, ACL, process, bundle, or synthetic action has yet
  occurred. Real/private images, WB, publication, Release, and push remain
  outside the authorization.

Machine-readable authorities:

- `pipeline/profile_media_master_architecture_confirmation_v1.0.json`
- `pipeline/selected_15_format_size_wb_matrix_v1.0.json`
- `pipeline/profile_size_wb_binding_applier_v1.py`

## Controlled PROFILE_PREP_5 result

- The exact user-authorized `PROFILE_PREP_5` run is complete and its one-shot
  capability is consumed. The current five-Artwork order is `1048`, `1042`,
  `1047`, `1050`, `1043`.
- Point-of-use identity checks passed for all five approved shared masters.
  The executor decoded those exact bytes and wrote a new isolated set of
  exactly `80` Media Master PNGs: `16` per Artwork, made from `10` common cards
  plus `6` exact-size slide-`06` variants. No earlier result was overwritten.
- The no-render configuration preceding the run attached `24` exact seller
  articles for `КИ1048`, `КИ1047`, `КИ1050`, and `КИ1043`; all six existing
  `КИ1042` bindings were preserved. Full Project/Registry application tests
  pass and all `30/30` rendered slide-`06` variants show the matching Artwork,
  selected size and full seller article.
- Independent post-run verification passes all `80/80` receipt hashes and
  image contracts (`1200 x 1600`, RGB PNG). Visual inspection finds no clipping
  or overlap. Four new Artworks correctly retain placeholders for unapproved
  marketplace title, Hero characteristics and material claims; those values
  must be owner-confirmed before final card content can be accepted.
- Fast workers were not used. Desktop JPG, mobile, WB, Release, publication and
  push counts are all zero. This is technical Stage-5 evidence, not Release or
  `MATRIX_PREP_15` authority. Exact results are
  `pipeline/profile_prep_5_seller_articles_application_v1.json` and
  `pipeline/profile_prep_5_visual_qa_v1.json`; the local consumed receipt is
  `generator/runtime/.runtime/controlled-stage-5-urban-v1/CONTROLLED_STAGE_5_RECEIPT.json`.

## What already works

- Vertical shared slide `07` now uses one exact reviewed flat materials asset
  with retained C2PA/ImageGen provenance and an exact vertical
  geometry-neutral certificate. It no longer depicts a product corner, side,
  backing, dimensions, or size-bearing ratio. Its three visible material
  statements remain hidden behind one derived authorization verdict plus four
  exact registry-derived supporting facts;
  absent facts produce the existing placeholder. This closes only slide `07`
  geometry treatment and does not unlock rendering or Release.
- The practical bundle is now connected to the canonical generator through a
  separate ignored runtime binding. A frozen external application overlay adds
  Pillow `12.3.0`, openpyxl `3.1.5`, and et_xmlfile `2.0.0` without a global or
  user install. Both complete trees and manifests are verified before the exact
  CPython `3.13.15` starts with `-I -S -E -B`. The canonical
  `project-generator --validate-config-only` path passes with verified module
  origins/versions, no real source, no output, and no execution unlock.
  Independent review passed `P0/P1/P2 = 0/0/0`; fresh suites passed
  `456 + 77 + 19 = 552/552`.
- A practical self-contained Windows dependency bundle now exists outside the
  repository using the exact official CPython `3.13.15`, NumPy `2.3.5`, and
  headless OpenCV `4.14.0.94` artifacts. All published sizes and archive hashes
  matched; the CPython SPDX sidecar was observed and retained. The exact bundle
  has `1047` manifest-bound files / `181036134` bytes and tree SHA-256
  `f47895ded71b5de6ffeb29acaadf13d90c2ef7df942c4b515670857336218986`.
  Its SPDX 2.3 inventory records `47` packages, `1046` non-SBOM files,
  package verification codes for analyzed components, explicit native-library
  relationships, and conservative `NOASSERTION` values where license
  provenance remains incomplete.
- The embedded interpreter passed the fixed synthetic in-memory `3 x 2` PNG
  import/decode smoke under `-I -S -E -B`, using NumPy `2.3.5` and OpenCV
  `4.14.0`. This is a practical compatibility result on the current Windows
  computer, not a clean-room or AppContainer attestation. No real/private image
  or project input was read.

- HeroGenerator is a substantial local Python candidate with batch preview, deterministic rendering, mobile exports, cache, OCR/visual QA, readiness reports, and human approval editors.
- A preview run exists for five artworks. Preflight and Fast Bulk completed, but this is evidence of preview capability only.
- The exact data-authority and Media Master rules are recorded in the current `pipeline/` files.
- The mandatory secret-safety policy and project-continuity protocol are active in `AGENTS.md`.
- The only discovered HeroGenerator source has been preserved as a 250-file source-only snapshot with per-file SHA-256 hashes and no high-confidence secret findings.
- The archived chat's dirty profile-pipeline worktree has been preserved as an 84-file state snapshot; no old authority file was promoted over the current `pipeline/` records.
- `HMOS_REPOSITORY` is the selected canonical Git target because its `main` shares history with cached `origin/main` and is at cached ahead/behind `0/0`.
- The dedicated local worktree `HMOS_STABILIZATION` on
  `codex/stabilization-20260809` contains the exact payload-integration commit
  `4198196f0c54cf42827e7075eed98650c9a76d9e`, whose parent is the pinned
  pre-integration commit `38f7601dd4563154b632ca5b2651653e043f6006`.
  This continuity-only finalization does not alter that payload; it may advance
  the branch head, while stabilization commits remain local and no network push
  was performed.
- The exact one-SKU selector, final singular-`record` locator contract, and
  aggregate-only source preflight are integrated in the 12-file local commit
  `0448d7ca99fa169b25b4b0e9f295bbd126d8c5f9`, parent
  `efdd5b24fecf438b5b854a9608356391ce059800`. The staged safety gate passed,
  and the full suites passed `272` generator + `77` pipeline + `19`
  stabilization = `368/368`. No push was performed.
- The separately authorized isolated
  `opencv-python-headless==4.14.0.94` installation passed wheel
  size/SHA-256 verification against official PyPI metadata. Isolated `cv2`
  imported as `4.14.0`, and synthetic `cvtColor`, `resize`,
  `warpPerspective`, and `GaussianBlur` checks passed `4/4` without GUI,
  project/source file I/O, real-image decode, render, or OCR. The base Python
  and its NumPy `2.3.5` remained unchanged.
- The four-file Phase 24 preparation boundary is integrated locally at commit
  `ce20243d53241c0bddf44862dba55ab82c84d558`, parent
  `b6c9344f53c425b13d6dfd51061385e215c9b201`, without push. Its strict
  metadata-free PNG ticket, opaque serialization denial, partial path/open
  identity defense, and unconditionally locked worker passed `282` generator +
  `77` pipeline + `19` stabilization = `378/378` unique tests. The safe CLI
  reads no private input and reports zero decoded sources.
- The Phase 25 official-artifact audit rejected source-only CPython `3.12.13`
  for the Windows worker and selected the exact normal-GIL CPython `3.13.15`
  x64 embeddable archive plus compatible exact NumPy and headless OpenCV
  wheels. This closes artifact selection only. R1 is superseded after three
  preparation-level P2 findings. R2 fixed `3/3` but is also superseded after
  one further P2. R3 fixed all `4/4` findings and established the exact-copy
  verification baseline: generator `324/324`, pipeline `77/77`, and
  stabilization `19/19`, for a unique `420/420` total. A staged diff-check then
  found one nonsemantic extra EOF blank byte in
  `generator/runtime/phase25_sandbox/__init__.py`; R3 is superseded solely for
  exact payload hygiene. Immutable R4 removes that one byte, keeps the other 15
  files byte-identical, contains `16` files / `191076` bytes, passes `42/42`
  focused mocked tests plus `14/14` AST parsing, and receives final independent
  review `P0/P1/P2 = 0/0/0`. Generator suite cardinality remains
  expected/unchanged at `324`; no fresh R4 full-suite execution is claimed. A
  later canonical-status review found a P1 because R4 retained
  isolated/noncanonical-candidate and pending-commit wording after canonical
  staging. R4 is superseded for that wording defect. R5 corrects only
  `generator/runtime/phase25_sandbox/AGENTS.md`, that runtime directory's
  `README.md`, and continuity status wording. Executable preparation logic,
  tests, security semantics, and hard locks are unchanged. R5 is integrated by
  this atomic local commit; no push. It contains no operational WinDLL backend
  or native result.
- Frozen Phase 26 R3 contains `19` package files / `77137` bytes and `17`
  marker-bound content files / `73854` bytes. Its package reports `46/46`
  focused pure tests and `15/15` AST parsing. Exact marker, manifest, and freeze
  hashes are recorded in the Phase 26 report. Independent review passed
  `P0/P1/P2 = 0/0/0`; canonical-layout mapping was `17/17` with zero collision
  or pre-existing target. R3 canonical suites passed
  `370/370 + 77/77 + 19/19 = 466/466`, and its official continuity validator
  returned `PASS_NO_WRITE`. Fresh R4 canonical suites pass
  `370/370 + 77/77 + 19/19 = 466/466`, and the current official continuity
  validator returns `PASS_NO_WRITE`. No
  Windows/AppContainer or native behavior executed.
- Its `.gitignore` now protects secrets, local generator overlays, controlled inputs and generated outputs. A reviewed 365-file import matches the evidence workspace byte-for-byte and remains local.
- Its `.gitattributes` keeps all rescue evidence byte-exact even with Windows `core.autocrlf=true`, preserving future manifest verification.
- A separate canonical active-development HeroGenerator source now exists under `generator/`; the immutable rescue remains untouched. The old external candidate is superseded evidence only.
- Generator execution remains fail-closed during stabilization. The two exact
  decision-bound local Preview capabilities for Artwork `1042` at
  `28 x 35 cm` were each consumed once. Neither authorizes a third run.
  Release, OCR, upload, WB, publication, push, other sizes, other Artworks, and
  mass generation remain blocked.
- The generator config loader is standard-library-only and fail-closed: CLI overrides named environment variables, examples are never selected automatically, local overlays can change only operational paths, destructive/runtime paths and filenames are contained, repository artifacts cannot escape `repository_root`, and non-empty legacy `size_variant_sources` are blocked.
- Corporate Registry data is limited to Product/Passport/SKU linkage and verification; it cannot supply or override size or seller-article authority. Same-size conflicting exact identities fail closed.
- Standalone approval editors route state through an ignored runtime root and reject absolute or traversing output paths; all editor mutation, refresh, cleanup, and server entry points are locked during stabilization.
- Synthetic tests cover config precedence, redacted CLI errors/metadata, product schema, exact identity, containment, approval state routing, current-authority enforcement, source syntax, and byte-exact rescue preservation without rendering or real product data.
- Exact seller-article identity in `pipeline/profile_size_wb_binding_applier_v1.py` now preserves leading/trailing characters and keeps Cyrillic `х`, Latin `x`, and `×` distinct. Regression tests use synthetic identifiers only.
- The archived profile preflight syntax and retired 1 GB gate were repaired only in a clearly quarantined `legacy-15x11` development copy. Low/unavailable memory is telemetry, not a blocker; the copy remains incompatible with current `240 / 10+1 / six-size` authority.
- Reviewed tracked `generator/runtime/config.base.json` and
  `generator/runtime/project.base.json` now provide complete no-write validation
  inputs. They contain no machine path or product identity, keep
  `size_variant_sources: []`, and explicitly mark inherited visual/physical
  values as non-production renderer defaults.
- The binding applier now selects one ignored local locator, pins the accepted
  matrix path/metadata/SHA-256, validates the complete upload/WB identity sets,
  and computes every profile change in memory before any transaction boundary.
  Real apply remains technically locked; the rollback engine is executable only
  inside a marked synthetic system-temp test root.
- `pipeline/exact_sku_10_plus_1_planner_v1.py` now validates a deterministic,
  no-write package plan: 10 exact shared cards plus one exact size slide 06,
  with file hashes, provenance, format/profile boundaries, collision checks,
  and explicit WB Release blockers.
- The pipeline now carries the pinned binding marker, exact Group Profile,
  format/orientation, and integer physical width/height into each planned
  product record. Its generated runner and historical renderer override are
  technical BLOCKED stubs and cannot import or invoke the renderer.
- The active generator has a frozen, standard-library physical-format plan.
  Every non-empty product catalog is validated against the pinned binding
  contract before output creation; the scene key comes only from the bound
  product format. Source-image ratio is retained as composition telemetry and
  project format overrides are blocked.
- The generator now has a frozen, standard-library exact-centimetre geometry
  plan derived only from that physical-format plan. It separates card canvas,
  full size, visible front, the 1 cm source band, 1 cm factual product depth,
  and the visual-QA boundary. The two one-centimetre values have separate
  semantic fields and provenance. Its derived 3×3 source topology owns every corner
  once and covers the source without gaps or positive-area overlap.
- Both transported physical-format and exact-geometry plans are validated by
  exact storage type before comparison. Runtime rederives both plans before
  image loading or output creation, routes only from the rederived plan, and
  includes the canonical geometry payload in every fast-cache fingerprint.
- Logical slide `06` now derives six separate frozen physical/exact plans rather
  than reusing the selected SKU plan. Its six expanded variants must match the
  six already validated product records exactly, are checked before the first
  output directory, and carry distinct policy/cache fingerprints through both
  sequential and fast-worker paths. This remains no-render and no-Release.
- Visual, project, overlay, and product JSON reject duplicate keys without
  printing the key or its value.
- A pure raster adapter now converts exact centimetres to a deterministic 3x3
  half-open pixel partition. It requires exact source/physical aspect, covers
  every source pixel once, excludes product depth from crop math, and grants no
  render or Release permission.
- A pure slide-geometry guard preserves the accepted `10+1` IDs and prevents
  shared slides from self-certifying as geometry-neutral. All ten exact current
  vertical shared configurations `01/02/03/04/05/07/08/09/10/11` now have
  narrow reviewed physical-geometry-neutral pins. The historical
  `01/02/03/04/07/08/09/10` configs/template bytes retain separate negative
  pins; the later exact slide pins supersede only their respective historical
  conflicts.
  Slide `08` contains no baked completeness claims. Dynamic contents require
  six exact linked verified SKU/Passport rows with one identical exact value;
  the current Approved Registry now supplies those six verified `КИ1042` rows
  and one identical confirmed Package Contents value. The prior rendered output
  remains a historical placeholder because no post-registration Preview/render
  or generator production-readiness recheck has run.
  Every square/horizontal form remains deliberately blocked.
- Each neutral-slide certificate is bound to the exact effective slide
  and to hashes of the contained template and optional lighting-template bytes.
  Caller-supplied hash fields are overwritten by actual file hashes before the
  policy and before output creation. Any byte or config change revokes the
  matching certificate fail-closed.
- The exact current vertical treatment audit is now explicit. All ten shared
  slides retain only their pinned neutral status, logical slide `06` retains
  six independent exact-size variants, and the redesign-required set is empty
  while the accepted ten-shared architecture remains unchanged.
- The standard-library Phase 20 treatment planner encodes that fixed map in an
  immutable zero-argument treatment plan and returns aggregate counts/locks
  only. Its focused suite, independent review, staged gate, and controlled
  local integration passed. Exact commit
  `80711852f96a5066d2a0497361b64ffeca9c32a7` has parent
  `14fafef8690f5041c2eeeb769e978fe46ca9bf8d`; no push occurred. The later
  exact slide decisions and current planner update record completion of that
  geometry-only treatment; they do not approve rendering.
- The template/lighting point-of-use boundary is now wired behind the execution
  lock. Preflight returns a separate hash-bound project copy; loading requires
  that digest, re-resolves and rereads a contained regular non-reparse PNG, and
  passes only the reverified bytes to the decoder. Missing/changed bytes,
  unsafe paths, forged handles, and `template_variants` fail closed.
- The logical `10+1` policy plus all six expanded slide-`06` policies must pass
  before the first output directory. Direct artwork processing rebuilds the
  six-size set before its execution lock and image I/O; future fast-cache
  identity uses the exact per-output geometry and slide-policy fingerprint.
- A path-free per-size source contract now proves whether six proposed
  SHA-256/pixel-extent records can satisfy all six exact geometries. It carries
  no local paths or business identities and explicitly leaves source locator,
  content review, visual QA, render, and Release unapproved.
- A separate no-render local locator boundary now exact-matches the bound
  Artwork and six sizes, requires a dedicated external marker root, verifies
  contained regular PNG bytes/hashes/dimensions, and rechecks bytes at point of
  use. Its plan now retains private Artwork and ordered six-handle-set
  commitments, so a plan created for one Artwork and one validated source root
  cannot be rebound to another same-format/same-size Artwork or assembled from
  handles validated under different roots. Its safe summaries expose no paths,
  Artwork identity, or source digests.
- A separate sealed no-I/O source-handoff preparation now binds those six
  opaque handles one-to-one to the six exact `06-WxH` geometry/output bindings.
  It rejects shared-slide IDs, cross-Artwork plans, reordered/missing/duplicate
  entries, and changed geometry/source/raster commitments. Every decode,
  content, provenance, visual-QA, render, and Release flag remains false; the
  render generator does not import or consume this handoff.
- A separate held logical routing plan now records seven shared-pixel slides,
  logical `06` as exact-size geometry evidence only, and `07/08/11` as
  source-independent. Inside the still locked render function,
  Artwork-derived accent and composition no longer affect post-processing for
  `06/07/08/11`; their fast fingerprints omit the Artwork filename and digest.
  Output directories/reports still use Artwork identity. This does not bypass
  the earlier batch preflight, which may still inspect candidate Artwork, and
  does not by itself connect either source locator.
- A separate pure combined handoff now composes that logical partition with one
  verified shared-source plan and the six exact `06-WxH` source-evidence
  bindings. The actual Artwork `1042` local plans pass with `16` path-free
  outputs (`7 + 6 + 3`) and every decode/render/Release flag false. This closes
  source mapping before execution. The later exact one-shot entry used this
  handoff to revalidate and stage only Artwork `1042` for its authorized local
  Preview; the ordinary `project_generator.py` entry remains disconnected and
  locked.
- The integrated Phase 16 implementation adds the exact root ignore rule and a
  separate standard-library no-write CLI. It selects one ignored product
  catalog and exact locator, uses the locator Artwork identity to select the
  exact bound record without normalization, validates all six PNGs, and emits
  aggregate status only. The render generator does not import this preflight.
- The separate one-SKU pilot locator was migrated to its final singular
  `record` schema and the actual private preflight returned `PASS_NO_RENDER`.
  It selected exactly one size, left five blocked, passed source integrity and
  exact geometry, and reported aggregate WB counts of zero assigned / one
  unassigned. It wrote no output and did not connect to the renderer.
- The Phase 17 local selective-integration package is retained as historical
  evidence of the earlier 62-file Phase 5–16 handoff. It is not the current
  payload and has no copy, stage, commit, push, render, data-read, or Release
  mode.
- The integrated Phase 18 read-only continuity validator checks the existing memory chain:
  mandatory documents and reading order, exact decision/report index coverage,
  accepted status vocabulary, accepted-matrix baseline
  `15 / 90 / 240 / 14 / 76 / 10+1` facts,
  lifecycle/Release blocks, and active-document secret/path hygiene. It creates
  no replacement manifest and has no repair or mutation mode. Independent
  review passed before canonical integration.
- The corrected Phase 19 v2r1 package at
  `.codex_work/phase19-selective-integration-v2r1-20260811/` preserved the exact
  Phase 5–18 delta as 68 files: 47 additions and 21 modifications, totalling
  1,192,580 bytes. Independent review, the pre-copy gate, the full staged gate,
  and all post-stage suites passed before the exact payload was committed
  locally. The package is now historical integration evidence with no apply,
  push, data, render, OCR, profile-apply, or Release authority.

## What is not production-ready

- Shared vertical geometry redesign is complete for exact current bytes only.
  Slides `01`–`04` are geometry-neutral shells, not content-approved composed
  cards. Slides `07` and `08` retain their recorded Registry guards; slides
  `09` and `10` remain claim-limited. All shared pixel consumers still await an
  approved Artwork source and composed content/mobile/visual QA. No
  rendered-card or Release approval exists.
- The ordinary runtime binding permits only no-write configuration validation
  and does not remove the generator execution lock. Three exact one-shot
  entries separately revalidated the frozen runtime, all-15 stage, Artwork
  `1042` source plan, policy fingerprints, and point-of-use bytes, then decoded
  those bytes in memory for consumed local Previews. These outputs are local
  candidates, not composed-content or Release approval.
- The third generated SKU candidate has `11/11` requested desktop/master
  cards and complete `320/375/430` mobile exports. Selected-output missing and
  raster-warning counts are zero; mobile set rhythm is `PASS`; `07/08` remain
  Registry-controlled placeholders. Product readiness and Release remain
  `BLOCKED`, and brand safety is `NOT_TESTABLE` because OCR was not authorized.
  The wrapped Preview warning is now fully visible at `320 px`. Manual review
  closes the earlier Hero, Interior, Details, and watermark findings, but
  slide `06-28x35` failed because stale baked text remained and the new
  missing-SKU sentence overlapped the size cards. The exact correction is now
  active but unrendered, so final visual QA remains blocked pending one new
  separately authorized Preview.
- The practical dependency bundle does not prove a closed Windows module set
  and did not use AppContainer. The older strict Stage A/Stage B/AppContainer
  path remains an optional assurance track rather than a blocker for ordinary
  local development. A real/private decode, renderer connection, content/visual
  QA, WB, publication, push, and Release remain separately blocked.

- Phase 27 R5 is not an operational supervisor, WAL, recovery vault, or native
  backend. It closes only the pure contract and canonical-mapping gate.
  Protected persistence and key protection, MAC/AEAD, live durable recovery,
  native supervisor/Job ownership, accepted topology/license closure, measured
  limits, operational controls and workers, module/native-DLL closure, causal
  evidence, and the full operational matrix remain open. The separate
  operational authorization is now recorded by Phase 28, but it does not make
  any of these technical prerequisites complete.
- The reviewed base configs are validation-ready but have not been render-tested;
  their inherited tuning and fixed physical-front defaults are not all-SKU authority.
- The controlled base Python still lacks OpenCV, so the renderer remains on its
  existing locked path. OpenCV `4.14.0` is available only in the separately
  versioned isolated target whose synthetic API smoke passed. No persistent
  path or environment change exposes that target to the generator, and the
  smoke does not authorize renderer import, real-image decode, or render.
- The Phase 24 coordinator is preparation only. Its portable `lstat`/`fstat`
  checks are partial TOCTOU hardening, not final Win32 handle/AppContainer
  proof. The current isolated OpenCV target is not a trust anchor. Phase 25 now
  has direct user authorization for the separate AppContainer, self-contained
  bundle, one fixed synthetic decode, and seven synthetic negative-test
  families, but none has executed or passed. A future real decode still needs
  a later exact one-shot user permission plus reviewed completed sandbox
  evidence.
- No confirmed `project_output_release` exists. Product Readiness in the inspected preview is blocked.
- The exact per-SKU `10+1` planner is proven on synthetic files, but package
  copying, emitted manifests, and Release integration remain locked.
- The profile/WB binding adapter has not been applied to real
  `generator_profiles`; no real local locator or product catalog was used.
- The exact raster partition is a reviewed no-render handoff, but Hero does not
  yet consume it or a depth/projection adapter. Legacy mirror,
  edge-repeat, extrapolated, flat, invented, and full-face duplication branches
  remain pre-unlock blockers.
- The accepted continuous source partition is 1 cm from every side: 2 cm total
  is removed from both full width and full height, so 35×44 cm becomes a
  33×42 cm visible front. The factual product depth is also exactly 1 cm under
  `decisions/2026-08-11-product-depth-one-cm-correction.md`. Source band and
  product depth remain
  separate concepts even though their values are equal. Side/corner projection
  and visual verification are still incomplete.
- The six accepted sizes do not all share one full or visible-front ratio.
  Slide `06` now has a separate exact no-render plan for every size, closing the
  selected-SKU reuse defect there. All ten shared vertical forms are now
  separately pinned as geometry-neutral. Exact-SKU promotion of a shared ID is
  still unauthorized while the accepted ten-shared/sixteen-asset architecture
  remains unchanged; the renderer cannot silently reuse one fixed product
  shape across all six sizes.
- Point-of-use asset verification is connected but remains behind a separate
  technical decoder lock. It closes template-byte races; it does not approve
  asset content, visual QA, Hero projection, or renderer execution.
- The exact continuous-source geometry gap now has an accepted local
  preparation solution for all `15` selected Artworks: `90` deterministic
  centered crops with exact physical ratios and byte-pinned locator records.
  This does not authorize using the per-size pixels on slide `06`; the accepted
  Size QA keeps `06` Artwork-free and uses those records only as exact-size
  geometry evidence.
- The populated six-size source locators remain disconnected from the ordinary
  render generator. Their internal Artwork/handle-set commitments and
  standalone no-I/O `06-WxH`
  handoff close only in-memory identity/mapping defects; they do not read or
  approve source content. The separate one-SKU private locator has been validated in
  no-write mode. The exact all-15 set now has separate direct user source-use
  authority, while digital signatures and external license audit remain
  unverified. Rendering, package
  emission, WB action, publication, push, and Release remain blocked. Phase 11
  intentionally supports only hydrated PNG sources.
- The isolated generator-source preparation closes the path-free source plus
  geometry-policy composition shape. The locked stage entry now constructs and
  transports the exact Artwork `1042` plan into the pure `process_artwork`
  validator, but the prepared payload reader remains unused and no ordinary
  render entry receives a plan. This is a pre-execution boundary rather than an
  implicit fallback to input-directory paths.
- The standalone all-15 stage command now closes that selection at the
  preflight boundary and records the exact `240`-route plan. The later core
  flag reaches this same validation and now sends only Artwork `1042` through
  the closed process boundary. A separate later execution decision is still
  required before any source payload or controlled render can consume the plan.
- Canonical stabilization integration of the reviewed Phase 5–18 payload is
  complete. This closes the pending code-transfer risk only; the v2r1 package
  and the historical Phase 17 package grant no production, render, profile-apply,
  push, or Release permission.
- The integrated Phase 18 validator passed, but its result proves structural
  consistency of the memory chain only; accepted decisions remain the
  authority.
- The integrated Phase 20 treatment planner proves only that the fixed
  treatment map and execution locks are encoded; no new template/config bytes,
  neutral certificate, content approval, renderer path, or production
  permission exists.
- Old external adapters and live configs still contain machine-specific paths,
  but they are superseded evidence and are no longer an active path source.
- The new binding locator, all-profile planner, and synthetic rollback engine
  exist. A real ignored locator has not been created or used here, and production
  workspace mutation remains locked pending an explicit acceptance decision.
- Legacy Batch 58/60 adapter code remains historical implementation material, but current configuration must keep `size_variant_sources: []` and cannot activate it.
- Square and horizontal rules exist, but the current 15-artwork matrix contains no square or horizontal records, so those batch paths are not yet proven.
- Source-vault execution is not proven. A builder script exists only in the
  external mixed evidence workspace, outside this canonical worktree; it is
  non-authoritative and no completed vault has been verified.
- The current workspace and remote Git histories are not safe to reconcile with bulk pull/reset/add/clean operations.
- Existing `HMOS_REPOSITORY` worktrees contain local modifications and untracked files, so stabilization must use a new clean worktree rather than either existing working directory.
- `tools/verify_full_face_source_wrap.py` is absent from the active external candidate, but an exact source candidate was recovered from an older backup: its size and timestamp match the active Python 3.12 bytecode header. It remains non-active until review and test.
- All three rescued profile asset packs remain quarantined: validation found stale pack hashes/statuses and one cross-profile asset reuse without explicit approval.

## Official Registry Create for the remaining 14 Artworks

- The user-authorized append-only Registry Create is complete for exact order
  `1048`, `1047`, `1050`, `1043`, `518`, `510`, `525`, `512`, `966`, `1101`,
  `2008`, `1136`, `396`, `598`.
- The transaction added `14` Product records, `14` verified Product Passports,
  `84` exact six-size SKU records, `84` Product-local Variant Codes, `112`
  ledger entries and `126` change events. Current totals are `16` Products,
  `16` Passports, `90` SKUs, `122` corporate objects and `138` change events.
- Allocated ranges are `PROD-000003`–`PROD-000016`, `PASS-000003`–
  `PASS-000016`, `SKU-000007`–`SKU-000090`, `LED-000011`–`LED-000122` and
  `CHG-000013`–`CHG-000138`. Every new Product has `VAR-0001`–`VAR-0006` in
  ascending size order. The next calculated identifiers remain unreserved:
  `PROD-000017`, `PASS-000017`, `SKU-000091` and Product-local `VAR-0007`.
- Every exact seller article is registered in its SKU Engineering Alias. The
  accepted matrix remains the WB/barcode source: all `13` existing pairs are
  preserved, all `71` absent pairs remain empty, and no WB identity, barcode or
  `SIZE-ID` was invented.
- All new Passports use confirmed `BR-0001 — HOLSTORY`, `CAT-0002 — Картины`,
  synthetic polyester canvas, digital printing, `CTR-0001 — Россия`, the exact
  Package Contents, and an empty Collection.
- Artifact-tool validation and visual workbook QA pass: `14/14 PASS`, `0 FAIL`,
  no formula errors, and `16` checked workbook renders. The current Approved
  Registry SHA-256 is `bc398436...d816ba`. The exact result is
  `pipeline/remaining_14_registry_create_result_v1.json`; a non-authoritative
  recoverable copy of the pre-transaction workbook is retained under the exact
  output path recorded there. The current full pipeline suite passes `141/141`;
  historical prewrite verifiers use that retained before-copy.
- Corporate Registry readiness is now `15/15`. The later user-authorized
  no-render configuration transaction copies the exact remaining `14` Product,
  Passport, `84` SKU and `84` Variant Code identities into both current Product
  Data copies and refreshes only the dependent stage hash. Exact binding is now
  `15/15` and `90/90` SKU, with all non-Registry product facts unchanged. The
  result is `pipeline/remaining_14_registry_to_stage_binding_result_v1.json`;
  three exact before-byte backups are retained at the paths recorded there.
  The runtime Product Data schema and independent exact binding verifier pass.
  The frozen standard stage entry still blocks on
  `BSP004_STAGE_MANIFEST_INVALID` because its immutable v2 receipt pins the
  earlier hashes; a separate narrow code-and-receipt repin is required.
  Full generator regression is `672/673`: the sole failure is the consumed
  historical Preview test still expecting the pre-remaining-14 Registry hash
  `5d10b6ef...adf10d2` instead of the current Approved Registry hash
  `bc398436...d816ba`. This configuration-only step did not alter that test or
  rerun Preview; reconciling its historical Registry pin also needs narrow code
  authority.
  Manual visual readiness remains `1/15`, so no controlled stage is unlocked.
  No source pixels, Artwork Preview/render, fast worker, WB action, Release,
  publication or push ran.

## Official Registry Create for КИ1042

- The user-authorized official Registry Create is complete in the Approved
  Product Master Registry: `PROD-000002`, linked verified `PASS-000002`, and
  six linked `SKU-000001`–`SKU-000006` records.
- Product-local Variant Codes are assigned by ascending size:
  `VAR-0001`–`VAR-0006` for `28 × 35`, `35 × 44`, `44 × 55`, `55 × 70`,
  `80 × 100`, and `100 × 120 см`.
- Each exact Upload-Excel seller article is stored in its SKU Engineering Alias:
  `КИ1042(28х35)`, `КИ1042(35х44)`, `КИ1042(44х55)`, `КИ1042(55х70)`,
  `КИ1042(80х100)`, and `КИ1042(100х120)`. No new `SIZE-ID` was invented.
- The Passport uses `BR-0001 — HOLSTORY`, internal name
  `Интерьерная картина КИ1042`, category `CAT-0002 — Картины`, approved
  Material/Country references, and the exact six readable sizes.
- The confirmed Package Contents is identical in the Passport and all six SKU
  rows: `Картина на подрамнике; комплект для крепления; защитная упаковка`.
- Ledger entries `LED-000003`–`LED-000010` and change events
  `CHG-000004`–`CHG-000012` are present. All populated row controls pass;
  workbook validation is `14/14 PASS`, `0 FAIL`, overall `PASS`, with no formula
  errors. Its post-pilot workbook SHA-256 `5d10b6ef...adf10d2` is now the
  historical before-state preserved by the later remaining-14 transaction.
- The old local application workbook remains evidence, but its blank-ID state
  is superseded. The earlier generator production-readiness v1 JSON is now
  historical pre-Create evidence.
- The later user-confirmed stage binding writes the exact registered chain into
  the current ignored R2 product data: `PROD-000002`, `PASS-000002`, six exact
  SKU IDs and `VAR-0001`–`VAR-0006`. Exact full seller article and exact
  readable Registry size are rechecked for every SKU.
- The historical post-КИ1042 frozen no-render runtime returned
  `PASS_NO_WRITE_CONFIG_VALIDATION` at `15` Artworks / `240` routes and reported
  Registry readiness `READY`, registration `COMPLETED`, verified SKU rows
  `6/6`, verified Passport links `6/6`, and Registry-to-stage-ready Artworks
  `1/15`. Its exact path-free result remains
  `pipeline/artwork_1042_production_registry_readiness_v3.json`; v2 is the
  historical pre-binding observation. Aggregate `15/15` binding is now proved
  separately by `pipeline/remaining_14_registry_to_stage_binding_result_v1.json`.
- No Artwork Preview/render, fast worker, WB action, Release, publication or
  push ran.

## Artwork 1042 approved marketplace copy

- The owner-confirmed copy package is active in the no-render generator path
  for exact Artwork `1042`, selected size `28×35`.
- Slide `01` now receives `Интерьерная картина` / `Городская улица` and the
  four Registry/decision-backed feature labels. The Wildberries name is
  `Картина на стену Городская улица на холсте 28×35 см`; `Рисунок картины` is
  `города и страны`.
- Every `06-WxH` output now receives only its matching full seller article:
  `КИ1042(28х35)`, `КИ1042(35х44)`, `КИ1042(44х55)`, `КИ1042(55х70)`,
  `КИ1042(80х100)` or `КИ1042(100х120)`. No size inherits another size's line,
  and no WB article was invented or displayed.
- Slide `09` retains the neutral title `Подарок`.
- The isolated exact stage validation passes at `15` Artworks / `240` routes
  with no decode, render or output for the current all-15 Registry-bound hashes.
  Marketplace copy and its mobile-only Hero
  correction have now been Previewed in consumed attempt `7`. The four feature
  labels pass at `320/375/430 px`, and the unchanged attempt-6 cards retain
  their accepted review. Manual visual readiness was `1/15` in the last frozen
  pre-execution aggregation. The later controlled Stage-1 run has completed its
  point-of-use source revalidation and technical execution. The later
  no-render five-size application passes with six exact article/size bindings;
  the separately authorized source-independent visual check now passes all
  six current slide-`06` variants. Each highlighted size has its matching full
  seller article, with no overlap or clipping. Artwork/photobank bytes were not
  accessed. Stages `5` and `15` still require batch
  visual QA for the other Artworks and separate exact execution authority.
- Exact application evidence is
  `pipeline/artwork_1042_marketplace_copy_application_v1.json` plus
  `pipeline/artwork_1042_mobile_hero_correction_application_v1.json` and
  `pipeline/artwork_1042_five_size_slide_seller_articles_application_v1.json`;
  the six-variant visual evidence is
  `pipeline/artwork_1042_six_size_slide06_visual_qa_v1.json`;
  the last
  pre-Stage-1 completion snapshot is
  `pipeline/hmos_mass_generator_completion_audit_v12.json`.
- Audit v12 remains immutable and now rejects the changed active generator hash
  as designed; it must not be presented as the current post-Stage-1 audit. Its
  controlled-readiness v13 dependency still verifies its exact pre-execution
  facts. Current Stage-1 truth is recorded separately by the execution and
  visual-QA result files above. The later aggregate completion audit v13 and
  readiness v14 now consume those records without rewriting v12 or readiness
  v13.

## MATRIX_PREP_15 no-render content activation

- The exact user-confirmed no-render transaction is active and recorded in
  `pipeline/matrix_prep_15_no_render_activation_application_v1.json`.
- Source preparation, source-use authority and Registry binding remain complete
  for all `15/15` Artworks. The exact `240` Media Master route remains the
  accepted Stage-15 scope.
- All `60` prepared seller-article/size lines for Artworks `518`, `510`, `525`,
  `512`, `966`, `1101`, `2008`, `1136`, `396`, and `598` are now connected.
  The existing `30` lines for `1048`, `1042`, `1047`, `1050`, and `1043` are
  preserved. The active exact total is `90/90`, six lines per Artwork.
- The already accepted common canvas, gallery-wrap, digital-print, mounting
  and package facts are now connected for all `15/15`: `14` newly bridged plus
  the unchanged Artwork `1042`. No new Registry identity or factual claim was
  created.
- The original `MATRIX_PREP_15` decision still created no individual copy. A
  later direct 2026-08-24 decision now separately activates working copy v1
  for the other `14` Artworks. No WB identity, SKU or Variant Code was
  invented by either transaction.
- Exact approval/request/Registry hashes fail closed. Focused current-contour
  tests pass `54/54`; standard frozen no-write validation passes at `15`
  Artworks / `240` planned routes with outputs unwritten, real sources unused
  and execution locked.
- This activation was a no-render preparation step. Its former statement that
  Stage-15 execution and composed visual QA were absent is superseded by the
  later exact controlled execution result below. Preview, fast workers, mobile
  export, WB, Release, publication and push were still not performed.

## Remaining-14 marketplace-copy working version 1

- Exact searches across the recovered upload books, current SEO working
  package and working grouping reports found all `84/84` seller-article rows,
  but found `0` approved individual SEO passports for Artworks `518`, `510`,
  `525`, `512`, `966`, `1101`, `2008`, `1136`, `396`, `598`, `1048`, `1047`,
  `1050`, and `1043`.
- `pipeline/remaining_14_marketplace_copy_owner_review_v1.json` remains the
  byte-pinned proposal source, but it is now approved only through
  `pipeline/remaining_14_marketplace_copy_approval_v1.json` and the direct
  `USER_CONFIRMED` decision dated 2026-08-24. Read alone, the proposal file is
  still not authority.
- Working version `1` is active in the locked no-render generator path for all
  exact `14` Artworks. It supplies approved primary/alternative titles,
  subjects, categories, WB `Рисунок картины`, SEO phrases, descriptions and
  six size-specific marketplace names per Artwork: `84` names in total. With
  the preserved KИ1042 authority, individual marketplace copy is active for
  `15/15` Artworks.
- A separate user-facing workbook was created under the recovered workspace
  output area with five sheets: plain-language instructions, 14-artwork
  review, SEO drafts, all `84` exact seller SKUs and source authority. It
  contains `252` formula cells for WB-title construction and length checks;
  post-export verification passes with no formula errors and every candidate
  title stays within the `60`-character limit at the longest size.
- The owner resolved the two old grouping conflicts: Artworks `518` and `525`
  use the active category `Животные`. The older analytical grouping remains
  historical evidence and was not rewritten.
- The new pure authority tests pass `5/5`, matrix integration tests pass `4/4`,
  and the application verifier passes `3/3`. Standard runtime validation
  returns `PASS_NO_WRITE_CONFIG_VALIDATION` at `15` Artworks / `240` planned
  routes with real sources unused, outputs unwritten and execution locked.
- No source pixel, decode, card Preview, card render, fast worker, mobile
  export, WB action, Release, publication, network upload or push was used.
  Working v1 may later be replaced only by a newly confirmed version.

## MATRIX_PREP_15 exact controlled execution — complete

- `pipeline/matrix_prep_15_execution_readiness_v2.json` and
  `pipeline/matrix_prep_15_controlled_execution_request_v1.json` remain the
  immutable pre-execution readiness/request evidence. Their former
  `0/240`/awaiting state is historical and must not be presented as current.
- The earlier controlled Stage-1 (`16` PNG) and Stage-5 (`80` PNG) runs remain
  valid technical evidence, but their bytes predate later seller-article and
  working-copy configuration changes. They must not be presented as the final
  current `240`-file Stage-15 set.
- The user-authorized executor reverified and decoded exactly the `15`
  approved sources at point of use and rendered sequentially into the new
  isolated root. It created exactly `240/240` watermarked RGB PNG Media Masters
  at `1200 x 1600`: `150` common cards and `90` size-specific slide-06 cards.
  Total bytes are `449435565`; earlier output roots were not overwritten.
- Independent verification reopened all `240` PNG files and matched every
  filename, Artwork/output identity, dimension, colour mode, byte count and
  SHA-256 record. The output-manifest digest is
  `325d78dffbe996c780a7efb4bb80e7c3df96e8995bf6afadd41c641b6a5d0d84`.
- Complete visual review found no blocking defect. Artworks `518`, `525`,
  `396`, and `598` keep a nonblocking warning: their approved source is
  `800 x 1000`, below the generator's recommended `900 px` minimum width, so
  very fine detail may be softer than with a larger source.
- Current evidence is `pipeline/matrix_prep_15_execution_result_v1.json`,
  `pipeline/matrix_prep_15_visual_qa_v1.json`,
  `pipeline/controlled_1_5_15_readiness_v14.json`, and
  `pipeline/hmos_mass_generator_completion_audit_v13.json`.
- All `732` current generator tests pass: `717` ordinary tests plus `15`
  frozen-runtime-only tests under their required isolated interpreter.
- Fast workers, desktop JPG, mobile output, WB, Release, publication, network
  upload and push were not run. Registry, Product Data and source files were
  not changed during Stage 15. Those gates remain outside this completed goal.

## Local Release Candidate for 15 Artworks — historical zero-output attempt

- The user authorized one new local clean candidate based on verified Stage
  `15`. The first exact attempt reverified and read all `15` approved sources,
  staged `15` byte-matching local source copies and remained sequential.
- It stopped before the first clean Media Master save. The preserved failed
  root contains `0/240` candidate PNG files; no old result was overwritten.
- The stop was caused by using the marketplace Release-readiness gate for a
  local visual candidate. All `240` planned outputs currently lack Registry
  category approval, Collection approval and separate brand-safety approval;
  the `90` size-specific outputs also lack SKU release permission. Collection
  was deliberately left empty earlier. These facts must remain honest and must
  not be filled or reclassified merely to create a local visual candidate.
- Exact failure evidence is
  `pipeline/local_release_candidate_15_failed_attempt_v1.json`. The later
  owner-confirmed recovery and fresh `v3` completion supersede this attempt as
  current state; its `0/240` root remains immutable historical evidence.
- Fast workers, WB, product Release, publication, network upload and push were
  not run. Registry, Product Data and original sources were not changed.

## Local Release Candidate v3 — technically complete, visually rejected

- The owner-confirmed fresh `v3` attempt reverified and read all `15` approved
  sources, then sequentially created exactly `240/240` clean RGB PNG Media
  Masters at `1200 x 1600` in the isolated root
  `generator/runtime/.runtime/local-release-candidate-15-v3`.
- All `240` files were reopened and verified for filename/identity, dimensions,
  colour mode, byte count and SHA-256. All `240` also match the exact verified
  Stage-15 pixels before its deterministic Preview-watermark transform, proving
  that the clean candidates contain no Preview watermark. The aggregate
  manifest is
  `ddeb1749827437f4a4bb4f386146b8f65df56643ad24ee8d55579edc0a6e8e24`.
- The earlier internal visual QA directly covered every Hero, every `28x35`
  size slide, all six size-specific slide-06 variants for Artwork `1042`, and
  every other layout family through the complete Artwork-1042 set. It found no
  obvious clipping or overlap, but it did not establish owner acceptance or
  marketplace suitability. The owner later rejected the design because the
  artwork is presented through circles, ovals and placeholder-like apertures
  instead of as a complete rectangular canvas. Artworks `518`, `525`, `396`,
  and `598` also retain the known source-resolution warning at `800 x 1000`.
- Exact current evidence is
  `pipeline/local_release_candidate_15_v3_independent_verification_v1.json`,
  `pipeline/local_release_candidate_15_v3_visual_qa_v1.json`, and
  `generator/runtime/.runtime/local-release-candidate-15-v3/LOCAL_RELEASE_CANDIDATE_15_V3_RECEIPT.json`.
- The old `v1` and `v2` roots remain unchanged at exactly `0/240` and `5/240`.
  Registry, Product Data and original sources were not changed. Fast workers,
  WB, product Release, publication, network upload and push did not run.
- This is preserved technical evidence only. The owner-visual rejection is
  recorded in
  `pipeline/local_release_candidate_15_v3_owner_visual_rejection_v1.json` and
  `decisions/2026-08-24-local-release-candidate-v3-visual-design-rejected.md`.
  Marketplace Release readiness remains `BLOCKED`; the result grants no
  publication authority.

## Local Release Candidate v2 recovery — historical partial attempt

- The owner confirmed the exact zero-output recovery. Its all-`240` local
  visual-data gate passed before rendering while marketplace Release readiness
  remained honestly `BLOCKED`.
- The recovery reverified and read the `15` approved sources and sequentially
  created five clean common slides (`01`–`05`) for Artwork `518`, then stopped
  before the first size-specific slide `06`. The `v2` root is preserved with
  exactly `5/240` candidate PNG files and no final receipt.
- The cause was an internal variable-routing defect: the per-slide repeat gate
  received a stale common-slide output ID instead of the current size-slide ID.
  This was not a new Registry, Product Data, source, content or authorization
  gap. The one-line routing defect is corrected without render, and focused
  regression tests pass `31/31`.
- Exact partial-attempt evidence is
  `pipeline/local_release_candidate_15_v2_partial_attempt_v1.json`. The later
  owner-confirmed isolated full `v3` attempt completed and supersedes this
  partial root as the current local-candidate result.
- Fast workers, WB, product Release, publication, network upload and push were
  not run. Registry, Product Data, original sources, `v1`, `v2`, and all older
  results were not changed or overwritten after the stop.

## Immediate stabilization priority

1. Keep real profile apply locked until the local locator/all-profile
   transaction contract receives a separate explicit acceptance decision.
2. Preserve the completed local integration commit and do not push it without
   explicit user approval; never repeat it through recursive copy or
   `git add .`.
3. Retain the direct user-confirmed usage-rights authority for Artwork `1042`.
   Technical signatures and external license audit remain absent; the current
   pilot visual QA is separately complete through attempt `7`. Independently
   preserve the reviewed Phase 25 preparation R5, locally integrated Phase 26
   R4, and frozen Phase 27 R5 preparation, and do not push. Before any host
   acquisition or native action, execute the authorized scope only through the
   Phase 28 gates: Stage A exact official-artifact observation; Stage B reviewed
   operational backend and calibration; then the final synthetic no-real-image
   run with cleanup/residual proof. Authorization is recorded, but every
   technical gate remains fail-closed until its evidence passes. Any further
   real decode needs a new exact one-shot user unlock; all seven Artwork `1042`
   Preview capabilities are already consumed.
4. Preserve the passing isolated OpenCV evidence without adding it to the base
   Python or generator path or treating it as the future worker trust anchor.
5. Preserve all ten exact vertical neutral pins as geometry-only evidence.
   The exact current vertical `01/02/03/04` outputs have now been reviewed in
   the completed 240-file Stage-15 set. This does not certify nonvertical forms
   or grant another execution unlock. Preserve the accepted `10+1` output
   composition.
6. Preserve the completed R2 first-tier source set, its `15` shared masters,
   `90` six-size records, `45/45` preflights, and exact `16/80/240` route
   commitments. Preserve the accepted combined source-use authority for the
   exact `15/15` current hashes; changed bytes do not inherit it. The corporate
   Registry and Registry-to-stage binding blockers are now closed for all exact
   `15/15` Artworks. The two current Product Data copies hash to
   `4058c3f4...bd2089`; the stage manifest hashes to `93db38b3...c4dd`.
   The user-authorized immutable-receipt/code repin is complete: both the
   standard and frozen no-render validators accept those exact bytes, and the
   full generator suite passes `732/732` using its required ordinary/frozen
   runners. The completed Preview now points to
   an explicitly marked reconstructed generator whose SHA-256 exactly matches
   the recorded historical bytes, plus the retained pre-remaining-14 Registry.
   The active generator remains bound to the current Registry. Current-source
   attempt `7` passes the mobile Hero correction. The frozen runtime consumed
   the current Registry `15/15`; current manual visual readiness is now `15/15`
   through the completed Stage-15 review. Stage `1` point-of-use source revalidation and its one
   exact technical execution are complete. The exact `PROFILE_PREP_5`
   seller-article transaction, five-source point-of-use revalidation,
   `80`-PNG run, independent verification and visual review are also complete;
   that one-shot capability is consumed. Individual marketplace copy working
   v1 is now owner-approved and connected for all remaining `14` Artworks.
   Exact Stage `15` execution and technical inspection are complete at
   `240/240`, but the equivalent composed visual design is owner-rejected and
   not production-suitable. Its one-shot capability is consumed and any
   rerender needs new exact authority.
   Any new
   current-source Artwork `1042` Preview remains a
   separate one-shot decision because all prior Preview capabilities are
   consumed. Keep every
   invented, mirrored, stretched, repeated-edge, extrapolated, and
   full-face-duplication mode blocked.
   Preserve the prior path-free provenance observation as a distinct historical
   evidence layer; do not relabel it as current for the nine changed hashes.
   Embedded-manifest and signature-backed provenance approval remain absent.
7. Add a locked-to-reviewed transition for emitting the already validated
   `10+1` manifest and package only after Product/SKU, QA, security, and Release gates.
8. After the remaining gates are reviewed, keep progression separated as one
   artwork, five, and all fifteen; no phase inherits Release permission.

No publication, Git push, mass regeneration, WB upload, deletion, or archive-folder cleanup is authorized by this document.
