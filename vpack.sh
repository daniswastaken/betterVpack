case "$1" in
    "--help")
        echo "Usage: vpack [option] [args]"
        echo "Options:"
        echo "  --help                      Show this help message"
        echo "  --link [name]               Create a link file for the specified name"
        echo "  --zpack [format] [folder]   Create a zip pack in the specified format (mcpack or mcaddon) from the given folder"
        echo "  --version                   Show the current version of vpack"
        echo "  --license                   Show the license information for vpack"
    ;;

    "--link")
        if command -v python3 &> /dev/null || command -v python &> /dev/null; then
            python3 src/vpack_source.py "$2.toml"
        else
            echo "Error: requires python3/python"
        fi
    ;;

    "--zpack")
        FOLDER_TARGET="$3"
        FORMAT_PACK="$2"

        if [ -z "$FOLDER_TARGET" ] || [ ! -d "$FOLDER_TARGET" ]; then
            echo "Error: folder target ${FOLDER_TARGET} is not found!"
            exit 1
        fi

        if [ "$FORMAT_PACK" = "mcpack" ]; then
            python3 src/vpack_zip.py mcpack ${FOLDER_TARGET}
        elif [ "$FORMAT_PACK" = "mcaddon" ]; then
            python3 src/vpack_zip.py mcaddon ${FOLDER_TARGET}
        else
            echo "Error: Format must be 'mcpack' or 'mcaddon'!"
        fi
    ;;

    "--version")
        grep . CHANGELOG.txt | tail -n 1
    ;;

    "--license")
        cat LICENSE
    ;;

    *)
        echo "Error: try use --help for more information!"
    ;;
esac