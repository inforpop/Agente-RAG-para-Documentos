# O que é RAG (Retrieval-Augmented Generation)

RAG significa Geração Aumentada por Recuperação. É uma arquitetura de agentes de IA que combina um mecanismo de busca em documentos com um modelo de linguagem. Em vez de responder apenas com o que aprendeu no treinamento, o agente primeiro recupera os trechos mais relevantes de uma base de documentos e depois gera a resposta usando esses trechos como contexto.

O pipeline de um agente RAG tem quatro etapas principais. A primeira é a ingestão, em que os documentos (PDF, Word, TXT, Markdown) são lidos e convertidos em texto. A segunda é a divisão em trechos, chamada chunking, em que o texto é quebrado em pedaços menores com sobreposição para não perder o contexto. A terceira é a indexação, em que cada trecho vira um vetor numérico, por exemplo com TF-IDF ou embeddings. A quarta é a recuperação e geração, em que a pergunta do usuário é vetorizada, os trechos mais parecidos são buscados e o modelo de linguagem escreve a resposta citando as fontes.

As vantagens do RAG são: respostas baseadas em documentos próprios da empresa, redução de alucinações, citação das fontes e atualização da base sem precisar treinar o modelo de novo. Basta adicionar um novo documento e reindexar.

A similaridade do cosseno é a métrica clássica mais usada para comparar a pergunta com os trechos. Ela mede o ângulo entre dois vetores: quanto mais próximo de 1, mais parecidos são os textos.
