# Vpack (Virtual Pack): CLI automation for Minecraft Bedrock Dev
software ini digunakan bagi siapa saja yang ingin membuat `Add-on Minecraft Bedrock` tapi malas untuk setup project.
dengan software ini, anda bisa setup project hanya dalam waktu 5-10 menit saja dengan hasil yang instan.
dibuat dengan `Python3.14.5`, software ini menyediakan banyak fitur-fitur canggih dan otomatis didalamnya.
- Dibuat oleh `CodingCraft`

# System: How system work ?
software ini punya beberapa argument penunjang untuk mengotomasi tugas setup project, di antara nya:
- `page` => menampilkan perintah dan requirement checker
- `link [toml_config_file]` => mengotomisasi tugas setup project menggunakan file TOML dengan instan

- `zpack [--mcpack|--mcaddon] [input]` => sebuah system pembungkus project berbasis ZIP, ada 2 cara kerja berbeda pada masing-masing flag. pertama `--mcpack`... fungsi ini cuma menerima 1 input folder project saja. sedangkan `--mcaddon` cuma menerima 1 input file text untuk membungkus beberapa project mcpack anda sekaligus lewat jalur file text yang berisi folder path project mcpack anda

- `commit [project] [branch]` => sebuah system opsional yang digunakan bagi developer yang mau upload code sumber nya langsung ke Github secara otomatis lewat CLI (Command Line Interface) Terminal, dilengkapi dengan system requirement checker yang membuat anda bisa cek apakah git anda tersedia di system atau tidak tanpa membebankan system anda.

- `backup [project]` => sebuah system opsional yang bisa anda gunakan untuk backup project anda, karena fungsi ini bersifat opsional... anda bisa backup project atau tidak sama sekali, secara default backup ini tidak akan berjalan otomatis bersamaan dengan dibuatnya sebuah project menggunakan `link`, anda harus melakukan nya manual agar tidak membebankan penyimpanan setiap kali ada perubahan pada stuktur ataupun alur project.

- `clean` => sebuah system pembersih total yang bisa anda gunakan untuk membersihkan `cache` pada folder `backup` agar peyimpanan anda menjadi lebih bersih. fungsi ini berjalan secara manual, sama seperti fungsi `backup`, fungsi ini juga bersifat opsional.

# System Requirement
- `python/python3`
- `git`

# key and value : manifest edition
`PROPERTIES`:
- format_version
- header
- modules
- depen
- cap
- metadata

`HEADERS`:
- allow_random_seed			`boolean`
- base_game_version			`vector`
- des       				`string`
- lock_template_options		`boolean`
- min_engine_version		`vector`
- name						`string`
- pack_scope				`[any][global][world]`
- version					`vector`

`MODULES`:
- des				        `string`
- type						`[resources][data][script]`
- version					`vector`

`DEPEN`:
- module_name				`string`
- version					`vector`

`CAP`			            `array`
- chemestry
- editorExtension
- experimental_custom_ui
- raytraced
- pbr

`METADATA`
- author					`array`
- license					`string`
- generated_with			`JSON Object`
- url						`string`

`LOCATIONBAR`
- path                      `string`

NOTE AUTO GENERATE:
- uuid						`string`
- language *type="script"*	`string`
- product_type				`string`

# Automation System : Beginner Error
- jika anda ingin membuat project baru dengan argument `link`, maka anda hanya perlu membuat nama file tanpa extension saja karena system sudah mengotomisasi bagian tersebut agar tidak terjadi `Invalid Extension`

- jika anda ingin membungkus project mcpack anda menggunakan argument `mcaddon`, anda wajib menggunakan file txt karena mcaddon adalah sebuah container yang berisi 2 atau lebih mcpack, maka nya system mewajibkan anda untuk menggunakan file txt supaya tugas membungkus tersebut di otomasi dengan cepat

- jika anda ingin membuat `manifest.json` dengan argument `link`, tapi malas membuat banyak key=value, maka anda boleh menulis hal-hal penting saja ke dalam file konfigurasi TOML nya dan system akan mengisi kekosongan sisa nya ke dalam `manifest.json`
