case "$1" in
    "--help")
        cat doc/README.md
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