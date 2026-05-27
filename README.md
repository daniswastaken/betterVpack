# vpack : minecraft bedrock add-on template script
this software for developer who don't want to setup the project.
only for `minecraft bedrock dev`.
this software made with python and bash, so it will be fast software.
write by `CodingCraft`

# System : how to work ?
`bash vpack.sh --link test/test` for example project template
`bash vpack.sh --help` for information about this software.
`bash vpack.sh --zpack mcpack example/starter_pack` for compress `starter_pack` folder into mcpack

# folder function
- `doc` folder is documentation of vpack software
- `example` folder is example mcpack project for testing
- `modules` folder is source code for developer who want build same thing like this.
- `src` folder is build code for link and zpack
- `test` folder just for testing feature only

# version 1.0.0 : early software
this software have 2 main function.
- `link`      generate project template from toml file configuration
- `zpack`     compress folder project into the mcpack or mcaddon

# version 1.0.0 : add new feature
- `version`   new version system
- `license`   license file doc

# key and value : manifest edition
`PROPERTIES`:
- format_version
- header
- modules
- dependencies
- capabilities
- metadata

`HEADERS`:
- allow_random_seed			boolean
- base_game_version			vector
- description				string
- lock_template_options		boolean
- min_engine_version		vector
- name						string
- pack_scope				[any][global][world]
- version					vector

`MODULES`:
- description				string
- type						[resources][data][world_template][script]
- version					vector

`DEPENDENCIES`:
- module_name				string
- version					vector

`CAPABILITIES`			array
- chemestry
- editorExtension
- experimental_custom_ui
- raytraced
- pbr

`METADATA`
- author					array
- license					string
- generated_with			JSON Object
- url						string

`LOCATIONBAR`
- path                      string

NOTE AUTO GENERATE:
uuid						string
language *type="script"*	string
product_type				string

# behind layers : automation code
- if you want to create new project with `--link`, it just need file name and don't need extension file. because system will be replace it with .toml
- if you want to build `manifest.json` but lazy to make many key=value, you can write important thing only, if you do that, system will be replace it with another key=value in manifest.json
- system automaticly create a new uuid when you make a new project.
