class calculator: 
    def add(self, a, b):
        return a + b

    def subtract(self, a, b):
        return a - b

    def multiply(self, a, b):
        return a * b

    def divide(self, a, b):
        if b == 0:
            raise ValueError("Cannot divide by zero")
        return a / b
    
    def power(self, a, b):
        return a ** b
    
    def validate_expression(self, expression):
        # Basic validation to check if the expression is valid
        allowed_chars = "0123456789+-*/^(). "
        for char in expression:
            if char not in allowed_chars:
                raise ValueError(f"Invalid character '{char}' in expression")
    
        return True
    
    def validate_token_sequence(self, tokens):
    # Helper to check if a token is a number
        def is_number(t):
            try:
                float(t)
                return True
            except ValueError:
                return False

        standard_operators = {'+', '*', '/', '^'}
        
        if not tokens:
            raise ValueError("Expression is empty.")

        for i, token in enumerate(tokens):
            if is_number(token):
                # Rule: Numbers must be separated by operators
                if i > 0 and is_number(tokens[i-1]):
                    raise ValueError("Invalid expression: Numbers must be separated by operators.")
                    
            elif token in standard_operators:
                # Rule: Standard operators (+, *, /, ^) must have a number to the left
                if i == 0 or not is_number(tokens[i-1]):
                    raise ValueError(f"Invalid expression: Operator '{token}' must have a number to its left.")
                
                # Rule: Standard operators must have a number (or a unary minus) to the right
                if i == len(tokens) - 1:
                    raise ValueError(f"Invalid expression: Operator '{token}' must have a number to its right.")
                if not is_number(tokens[i+1]) and tokens[i+1] != '-':
                    raise ValueError(f"Invalid expression: Operator '{token}' is missing a valid right operand.")
                    
            elif token == '-':
                # Rule: Minus is a special case (can be unary or binary) but MUST have a number to its right
                if i == len(tokens) - 1:
                    raise ValueError("Invalid expression: Minus symbol '-' must have a number to its right.")
                if not is_number(tokens[i+1]):
                    raise ValueError("Invalid expression: Minus symbol '-' must be immediately followed by a number.")

        return True
    
    def process_unary_minus(self, tokens):
        processed_tokens = []
        i = 0
        while i < len(tokens):
            token = tokens[i]
            if token == '-':
                if i == 0 or tokens[i-1] in ['+', '-', '*', '/', '^']:
                    # Ensure there is a next token to merge with
                    if i + 1 < len(tokens):
                        processed_tokens.append('-' + tokens[i+1])
                        i += 2
                        continue
            processed_tokens.append(token)
            i += 1
        return processed_tokens

    def evaluate_expression(self, expression):
        while '(' in expression:
            start = expression.rfind('(')
            end = expression.find(')', start)
            if end == -1:
                raise ValueError("Mismatched parentheses")
            sub_expr = expression[start + 1:end]
            sub_result = self.evaluate_simple_expression(sub_expr)
            
            # Use 'n' for negative results inside parentheses (to avoid confusion with subtraction)
            if sub_result < 0:
                sub_result_str = f"n{abs(sub_result)}"
            else:
                sub_result_str = str(sub_result)
                
            expression = expression[:start] + sub_result_str + expression[end + 1:]
            
        return self.evaluate_simple_expression(expression)

    def evaluate_simple_expression(self, expression):
        # Add spaces around operators so that it is compatible with split method
        for operator in ['+', '-', '*', '/', '^']:
            expression = expression.replace(operator, f" {operator} ")

        tokens = expression.split()

        #Restore the negative numbers protected by the 'n' placeholder before validation
        tokens = ['-' + t[1:] if t.startswith('n') else t for t in tokens]

        if not self.validate_token_sequence(tokens):
            raise ValueError("Invalid expression: Token sequence is not valid.")

        # 1. Exponents 
        while '^' in tokens:
            index = tokens.index('^')
            base = float(tokens[index - 1])
            exponent = float(tokens[index + 1])
            result = self.power(base, exponent)
            tokens[index - 1:index + 2] = [str(result)]
            
        # Deal with negative numbers
        tokens = self.process_unary_minus(tokens)
            
        # 2. Multiplication and Division (Left-to-Right)
        while '*' in tokens or '/' in tokens:
            if '*' in tokens and '/' in tokens:
                index = min(tokens.index('*'), tokens.index('/'))
            elif '*' in tokens:
                index = tokens.index('*')
            else:
                index = tokens.index('/')
                
            operator = tokens[index]
            left = float(tokens[index - 1])
            right = float(tokens[index + 1])
            
            if operator == '*':
                result = self.multiply(left, right)
            else:
                if right == 0:
                    raise ValueError("Cannot divide by zero")
                result = self.divide(left, right)
            tokens[index - 1:index + 2] = [str(result)]
        
        # 3. Addition and Subtraction (Left-to-Right)
        while '+' in tokens or '-' in tokens:
            if '+' in tokens and '-' in tokens:
                index = min(tokens.index('+'), tokens.index('-'))
            elif '+' in tokens:
                index = tokens.index('+')
            else:
                index = tokens.index('-')
                
            operator = tokens[index]
            left = float(tokens[index - 1])
            right = float(tokens[index + 1])
            
            if operator == '+':
                result = self.add(left, right)
            else:
                result = self.subtract(left, right)
            tokens[index - 1:index + 2] = [str(result)]
            
        return float(tokens[0])

def main():
    calc = calculator()
    while True:
        print("Enter expression to calculate: (complex expressions with +, -, *, /, ^, and parentheses are supported)")
        print("Type 'exit' to quit.")
        expression = input()
        if expression.lower() == 'exit':
            break
        try:
            if calc.validate_expression(expression):
                result = calc.evaluate_expression(expression)
                print(f"Result: {result}")
        except ValueError as e:
            print(f"Error: {e}")
if __name__ == "__main__":
    main()