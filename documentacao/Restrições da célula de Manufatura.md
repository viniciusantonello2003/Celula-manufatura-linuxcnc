# Restrições da Célula de Manufatura

* A célula deve esperar até que seja detectada uma peça na bancada de alimentação de peças.
* O Robô deve pegar a peça e levar ao torno Mirac, mas deve primeiro esperar que o torno abra a porta.
* Com a porta aberta o robô deve posicionar a peça na placa de 3 castanhas esperar que as castanhas do torno se fechem para soltar a peça e sair de dentro do torno para só então a porta fechar e começar a usinagem.
* Quando o torno terminar a peça o robô deve levar a uma inspeção depois levar a peça a fresadora e a mesma dinâmica de abrir a porta, posicionar a peça, fechar morsa, robô recua e fechar a porta e por fim inspecionar novamente.
* O robô não deve ficar ocioso desnecessariamente: quando ele colocar a peça na Triac e ele detectar que tem peça bruta na bancada de alimentação o robô já deve começar a fabricar a nova peça.
* O torno Mirac é o que tem o processo mais demorado, então o robô deve esperar o torno terminar a peça para levar para a fresadora.
* Se a estação de Inspeção 1 estiver ocupada por uma peça (aguardando a Triac desocupar), o Torno não poderá descarregar quando terminar a sua peça. Deve ter prioridade clara para esvaziar a Estação 1 antes de descarregar o torno.
