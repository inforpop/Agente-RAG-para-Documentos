# Sobre o projeto e o autor

Este projeto prático foi desenvolvido por Pedro Paulo Ribeiro, cientista de dados formado em Ciência de Dados e desenvolvedor de sistemas desde 1987. O site profissional é www.inforpop.com e os contatos estão no cabeçalho do dashboard: WhatsApp, e-mail e LinkedIn.

Os valores do trabalho são Qualidade, Agilidade e Simplicidade.

O Agente RAG para Documentos foi construído em Python com Flask. O dashboard tem duas abas: Computação Clássica e Computação Quântica. Na aba clássica a recuperação usa TF-IDF com similaridade do cosseno. Na aba quântica a recuperação usa codificação por amplitude, Swap Test e algoritmo de Grover.

O agente aceita documentos nos formatos PDF, DOCX, TXT e MD, com limite de 10 MB por envio. Se a variável de ambiente ANTHROPIC_API_KEY estiver configurada, as respostas são escritas por um modelo de linguagem Claude usando somente os trechos recuperados. Sem a chave, o agente funciona em modo extrativo local, sem custo, selecionando as frases mais relevantes dos documentos.

A implantação é feita no Heroku com Gunicorn. Os arquivos Procfile, requirements.txt e .python-version já estão prontos no repositório.
