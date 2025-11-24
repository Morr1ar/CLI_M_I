import sys
import re


def tokenize(text):
    tokens = []
    pos = 0
    patterns = [
        ('NUMBER', r'\d+'),
        ('ARRAY_START', r'\(\{'),
        ('ARRAY_END', r'\}\)'),
        ('DICT_START', r'\['),
        ('DICT_END', r'\]'),
        ('ARROW', r'=>'),
        ('COMMA', r','),
        ('SEMICOLON', r';'),
        ('LET', r'let\b'),
        ('CONST_REF', r'\$[_A-Z][_a-zA-Z0-9]*\$'),
        ('NAME', r'[_A-Z][_a-zA-Z0-9]*'),
        ('EQUALS', r'='),
        ('WHITESPACE', r'[ \t\n\r]+'),
    ]
    
    while pos < len(text):
        matched = False
        for token_type, pattern in patterns:
            regex = re.compile(pattern)
            match = regex.match(text, pos)
            if match:
                value = match.group(0)
                if token_type != 'WHITESPACE':
                    tokens.append((token_type, value))
                pos = match.end()
                matched = True
                break
        if not matched:
            print(f"Syntax error: unexpected character '{text[pos]}' at position {pos}", file=sys.stderr)
            sys.exit(1)
    
    return tokens


def parse(tokens):
    constants = {}
    pos = [0]
    
    def current():
        return tokens[pos[0]] if pos[0] < len(tokens) else None
    
    def consume(expected_type):
        token = current()
        if not token or token[0] != expected_type:
            print(f"Syntax error: expected {expected_type}, got {token}", file=sys.stderr)
            sys.exit(1)
        pos[0] += 1
        return token[1]
    
    def peek():
        return current()
    
    def parse_value():
        token = peek()
        if not token:
            print("Syntax error: unexpected end of input", file=sys.stderr)
            sys.exit(1)
        
        if token[0] == 'NUMBER':
            pos[0] += 1
            return int(token[1])
        elif token[0] == 'ARRAY_START':
            return parse_array()
        elif token[0] == 'DICT_START':
            return parse_dict()
        elif token[0] == 'CONST_REF':
            pos[0] += 1
            const_name = token[1][1:-1]
            if const_name not in constants:
                print(f"Syntax error: undefined constant '{const_name}'", file=sys.stderr)
                sys.exit(1)
            return constants[const_name]
        else:
            print(f"Syntax error: unexpected token {token}", file=sys.stderr)
            sys.exit(1)
    
    def parse_array():
        consume('ARRAY_START')
        items = []
        
        if peek() and peek()[0] != 'ARRAY_END':
            items.append(parse_value())
            while peek() and peek()[0] == 'COMMA':
                consume('COMMA')
                if peek() and peek()[0] != 'ARRAY_END':
                    items.append(parse_value())
        
        consume('ARRAY_END')
        return items
    
    def parse_dict():
        consume('DICT_START')
        items = {}
        
        if peek() and peek()[0] != 'DICT_END':
            name = consume('NAME')
            consume('ARROW')
            value = parse_value()
            items[name] = value
            
            while peek() and peek()[0] == 'COMMA':
                consume('COMMA')
                if peek() and peek()[0] != 'DICT_END':
                    name = consume('NAME')
                    consume('ARROW')
                    value = parse_value()
                    items[name] = value
        
        consume('DICT_END')
        return items
    
    def parse_statement():
        if peek() and peek()[0] == 'LET':
            consume('LET')
            name = consume('NAME')
            consume('EQUALS')
            value = parse_value()
            consume('SEMICOLON')
            constants[name] = value
        else:
            print(f"Syntax error: unexpected token {peek()}", file=sys.stderr)
            sys.exit(1)
    
    while pos[0] < len(tokens):
        parse_statement()
    
    return constants


def to_toml(constants):
    lines = []
    
    def format_value(value, indent=0):
        if isinstance(value, int):
            return str(value)
        elif isinstance(value, list):
            if not value:
                return "[]"
            items = ", ".join(format_value(item, indent) for item in value)
            return f"[{items}]"
        elif isinstance(value, dict):
            if not value:
                return "{}"
            result = []
            for key, val in value.items():
                if isinstance(val, dict) and val:
                    result.append(f"{key} = {{")
                    for subkey, subval in val.items():
                        result.append(f"  {subkey} = {format_value(subval, indent + 2)}")
                    result.append("}")
                else:
                    result.append(f"{key} = {format_value(val, indent)}")
            return "\n".join(result)
        return str(value)
    
    for name, value in constants.items():
        if isinstance(value, dict) and value:
            has_dict_values = any(isinstance(v, dict) for v in value.values())
            if has_dict_values:
                lines.append(f"[{name}]")
                for key, val in value.items():
                    if isinstance(val, dict):
                        lines.append(f"[{name}.{key}]")
                        for subkey, subval in val.items():
                            lines.append(f"{subkey} = {format_value(subval)}")
                    else:
                        lines.append(f"{key} = {format_value(val)}")
            else:
                lines.append(f"[{name}]")
                for key, val in value.items():
                    lines.append(f"{key} = {format_value(val)}")
        else:
            lines.append(f"{name} = {format_value(value)}")
    
    return "\n".join(lines)


def main():
    input_text = sys.stdin.read()
    tokens = tokenize(input_text)
    constants = parse(tokens)
    toml_output = to_toml(constants)
    print(toml_output)


if __name__ == "__main__":
    main()
