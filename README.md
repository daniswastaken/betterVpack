# Vpack : CLI automation for Minecraft Bedrock Dev
this software for developer who don't want to setup the project.
only for `minecraft bedrock dev`.
this software made with python, so it will be fast software.
write by `CodingCraft`

# System : how to work ?
- `python3 vpack.py page` for information about this software like help command, version, and requirement checker
- `python3 vpack.py link test/test` for example project template
- `python3 vpack.py mcpack example/starter_pack` for compress `starter_pack` folder into mcpack
- `python3 vpack.py mcaddon example/starter_pack.mcpack` for contain `starter_pack.mcpack` into mcaddon
- `python3 vpack.py commit example` for upload single project on example folder into github repository
- `python3 vpack.py commit --all` for push all of project folder into github repository

# What is deffirent between only path and --all in commit function ?
Use a specific path to push a single project, or use --all to upload all projects listed in your configuration file to your GitHub repository.

# System Requirement
- `python/python3`
- `git`

# folder function
- `example` folder is example mcpack project for testing
- `test` folder just for testing feature only

# version 1.0.0 : early software
this software have 3 main function.
- `link`      generate project template from toml file configuration
- `mcpack`    compress folder project into the mcpack
- `mcaddon`   compress folder project into the mcaddon
- `page`      more information about software
- `commit`    auto upload project to github repository

# key and value : manifest edition
`PROPERTIES`:
- format_version
- header
- modules
- dependencies
- capabilities
- metadata

`HEADERS`:
- allow_random_seed			`boolean`
- base_game_version			`vector`
- description				`string`
- lock_template_options		`boolean`
- min_engine_version		`vector`
- name						`string`
- pack_scope				`[any][global][world]`
- version					`vector`

`MODULES`:
- description				`string`
- type						`[resources][data][script]`
- version					`vector`

`DEPENDENCIES`:
- module_name				`string`
- version					`vector`

`CAPABILITIES`			`array`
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

# behind layers : automation code
- if you want to create new project with `--link`, it just need file name and don't need extension file. because system will be replace it with .toml
- if you want to wrippe your mcpack project using `--mcaddon`, it just need file name and don't need extension file, because system will be replace it with .txt
- if you want to build `manifest.json` but lazy to make many key=value, you can write important thing only, if you do that, system will be replace it with another key=value in manifest.json
- system automaticly create a new uuid when you make a new project.
