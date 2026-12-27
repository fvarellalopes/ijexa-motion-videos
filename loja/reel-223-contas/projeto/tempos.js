// tempos do reel (segundos). voz a.wav, com pausas extras entre os blocos. [inicio na voz, fim na voz, deslocamento, legenda]
const FALAS=[[0.01,2.72,.35,'223 contas de vidro.'],[3.39,5.96,.35,'Foi tudo o que a escavação encontrou de pessoal,'],[6.33,8.03,.35,'junto aos restos mortais.'],
[8.71,9.37,.95,'Rio de Janeiro.'],[9.85,11.70,.95,'Cemitério dos Pretos Novos.'],[12.41,14.80,.95,'De 1769'],[15.04,16.65,.95,'a 1830,'],[17.03,20.64,.95,'ali foram enterrados africanos que morriam depois da chegada,'],[21.05,22.46,.95,'antes de serem vendidos.'],
[23.12,26.41,1.65,'O lugar reapareceu em 1996,'],[26.69,27.84,1.65,'na reforma de uma casa.'],
[28.63,30.86,2.2,'As contas eram pequenas, simples.'],[31.18,32.52,2.2,'Muitas, brancas.'],
[33.07,34.15,2.6,'Para os pesquisadores,'],[34.41,37.07,2.6,'o que valia mais teria sido tirado antes.'],
[37.58,38.74,3.2,'Não sabemos de quem eram.'],[39.32,41.93,3.4,'Sabemos que alguém as guardou durante a travessia.'],[42.55,43.87,4.2,'Você já conhecia essa história?']];
const DUR=52.6,FPS=30,CARTAO=48.7;
if(typeof module!=='undefined')module.exports={FALAS,DUR,FPS,CARTAO};
