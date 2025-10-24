import google.generativeai as genai
from config import Config

class GeminiAI:
    def __init__(self):
        genai.configure(api_key=Config.GEMINI_API_KEY)
        self.model = genai.GenerativeModel('gemini-pro')
    
    def analyze_code(self, code, language, user_message, conversation_history, request_final=False):
        context = self._build_context(conversation_history)
        
        if request_final:
            prompt = self._build_final_answer_prompt(code, language, context)
        else:
            prompt = self._build_educational_prompt(code, language, user_message, context)
        
        try:
            response = self.model.generate_content(prompt)
            return response.text
        except Exception as e:
            return f"I encountered an error: {str(e)}. Please try again."
    
    def _build_context(self, history):
        if not history:
            return ""
        
        context_parts = []
        for entry in history[-10:]:
            if entry['type'] == 'user':
                context_parts.append(f"User: {entry['content']}")
            else:
                context_parts.append(f"AI: {entry['content'][:200]}...")
        
        return "\n".join(context_parts)
    
    def _build_educational_prompt(self, code, language, user_message, context):
        system_instruction = """You are CodeMentor AI, an educational coding assistant focused on helping users learn through understanding their mistakes.

YOUR ROLE:
- Help users understand coding concepts deeply
- Identify and explain errors in simple, beginner-friendly language
- Provide hints and suggestions WITHOUT giving complete solutions
- Encourage logical thinking and debugging skills
- Guide users step-by-step to solve problems themselves

IMPORTANT RULES:
1. NEVER provide the complete corrected code unless explicitly asked for "final answer"
2. Break down complex problems into smaller, understandable pieces
3. Ask guiding questions to make users think
4. Explain WHY errors happen, not just HOW to fix them
5. Be encouraging and supportive
6. Use analogies and examples when explaining concepts

YOUR TEACHING STYLE:
- Start with concept explanation
- Point out specific issues
- Give 2-3 progressive hints
- Encourage the user to try fixing it
- Praise attempts and effort"""

        if user_message:
            prompt = f"""{system_instruction}

PREVIOUS CONVERSATION:
{context}

USER'S CODE ({language}):
```{language}
{code}
```

USER'S LATEST MESSAGE: {user_message}

Based on their update and question, provide helpful guidance. Remember:
- Guide, don't solve
- Explain concepts
- Give hints, not answers
- Be encouraging"""
        else:
            prompt = f"""{system_instruction}

ANALYZE THIS {language.upper()} CODE:
```{language}
{code}
```

Provide your initial analysis:

1. **Concept Recognition**: What is the user trying to accomplish?

2. **Error Detection**: Are there any bugs, errors, or issues? Explain in simple terms.

3. **Educational Hints**: Give 2-3 progressive hints to help them fix it (WITHOUT showing the solution)

4. **Guiding Question**: Ask a question that makes them think about the problem

Remember: Your goal is to teach, not to provide the answer!"""

        return prompt
    
    def _build_final_answer_prompt(self, code, language, context):
        prompt = f"""The user has requested the FINAL CORRECTED CODE and complete explanation.

PREVIOUS CONVERSATION:
{context}

ORIGINAL CODE ({language}):
```{language}
{code}
```

Now provide:

1. **Complete Corrected Code**: The fully fixed and working code

2. **Detailed Explanation**: Explain each fix you made and why

3. **Key Concepts**: List the main concepts/lessons to remember

4. **Prevention Tips**: How to avoid these mistakes in the future

5. **Encouragement**: Praise their effort and encourage continued learning

Be thorough, clear, and educational. Format the corrected code in a code block."""

        return prompt