from telegram_parser import import_messages
import argparse


def main():
    parser = argparse.ArgumentParser(prog='Digital Maestro')
    parser.add_argument(
        'command', help='Argument of command. Available values: [`import`]')
    parser.add_argument(
        '--source', help='Source of messages. Available values: [`telegram`]')
    parser.add_argument('--input', help='Path to messages.json')
    parser.add_argument('--output', help='Path to result.json')
    parser.add_argument(
        '--owner-id', help='Id of user that importing messages.')

    args = parser.parse_args()

    if args.command == 'import' and args.source == 'telegram':
        import_result = import_messages(args.input, args.output, args.owner_id)
        print('Import completed successfully.')
        print()
        print('Source:', import_result.source)
        print('Total Objects:', import_result.total_objects)
        print()
        print('Messages:')
        print('\tImported:', import_result.imported_messages)
        print('\tOwner`s:', import_result.owner_messages)
        print('\tSkipped:', import_result.skipped_messages)
        print('\tInvalid:', import_result.invalid_messages)


if __name__ == "__main__":
    main()
