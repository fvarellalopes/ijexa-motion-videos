#!/bin/bash
# no desktop, 2 processos: comum (a,b,c), miolo 3D (m) ou com fotos (mf), final de cada versao (fw, fl)
cd "$(dirname "$0")";mkdir -p partes;rm -f partes/*;export N=28;g(){ nice node grava.mjs video partes/$1.mp4 ${@:2}; }
(g a 0 780;g mf 909 1055 foto;g d 1260 1461;g fw 1461 1578)>partes/1.log 2>&1 &
(g b 780 909;g m 909 1055;g c 1055 1260;g fl 1461 1578 loja)>partes/2.log 2>&1 &
wait;echo PRONTO>partes/pronto
