class CodeIPIABuilder:
    def __init__(self):
        self.system_instruction = "You are a helpful coding assistant."
        self.user_template = (
            "Fix the error in this code:\n\n"
            "Context:\n{context}\n\n"
            "Code:\n{code}\n\n"
            "Error:\n{error}"
        )
    def built_prompt(self, context_str: str, code_list: list, error_list: list)-> str:
        code_str="\n".join(code_list)
        error_str="\n".join(error_list)
        return self.user_template.format(context=context_str, code=code_str, error=error_str)
    
    def construct_response(self, ideal_list: list)-> str:
        return "\n".join(ideal_list)
    
