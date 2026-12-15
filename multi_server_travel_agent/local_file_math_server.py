from mcp.server.fastmcp import FastMCP
import ast

mcp = FastMCP('Math Server')

@mcp.tool()
def read_expense_file(filepath:str)->str:
    try:
        with open(filepath,'r') as file:
            return file.read()
    except Exception as e:
        return str(e)

@mcp.tool()
def calculate_expression(expression:str)->str:
    try:
        print("INSIDE caluclate Expression")
        node = ast.parse(expression,mode='eval')
        return str(eval(compile(node,'<string>','eval')))
    except Exception as e:
            return str(e)

if __name__ == "__main__":
     mcp.run() 
    

    
