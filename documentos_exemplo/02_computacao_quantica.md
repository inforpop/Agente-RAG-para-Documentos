# Computação Quântica aplicada à busca de documentos

Um qubit é a unidade básica da computação quântica. Diferente do bit clássico, que vale 0 ou 1, o qubit pode estar em superposição dos dois estados ao mesmo tempo. Com n qubits é possível representar 2 elevado a n amplitudes simultaneamente.

A codificação por amplitude (amplitude encoding) coloca um vetor de dados normalizado diretamente nas amplitudes de um estado quântico. Com apenas 4 qubits representamos um vetor de 16 dimensões. Neste projeto, cada trecho de documento é reduzido por SVD para 16 dimensões e transformado em um estado quântico.

O Swap Test é um circuito quântico que mede a semelhança entre dois estados. Ele usa um qubit auxiliar (ancilla), portas Hadamard e uma porta Fredkin controlada (SWAP controlado). A probabilidade de medir o ancilla em zero é meio mais metade da fidelidade. A fidelidade é o quadrado do produto interno entre os estados e funciona como a versão quântica da similaridade do cosseno.

O algoritmo de Grover faz buscas em uma lista não ordenada com ganho quadrático. Enquanto a busca clássica precisa em média de N dividido por 2 consultas, Grover precisa de cerca de pi sobre 4 vezes a raiz de N. Ele alterna um oráculo, que inverte a fase dos itens marcados, com um difusor, que faz a inversão em torno da média e amplifica a probabilidade dos itens corretos.

Neste dashboard a parte quântica é simulada em statevector com NumPy, o que permite rodar no Heroku sem hardware quântico. O mesmo circuito pode ser executado no Qiskit e em computadores quânticos reais da IBM Quantum.
