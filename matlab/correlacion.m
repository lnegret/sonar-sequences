function GC = correlacion(ss1,ss2)
%% algunos ejemplos que pueden usarse
% ss1 = shift(5,2,271,26); ss2 = shift(7,1,37,8);
% ss1 = shift(5,2,271,26); ss2 = bose(7,1,37);
% ss1 = bose(5,2,271); ss2 = bose(7,1,37);
% ss1 = shift(5,2,271,26); ss2 = shift(5,2,271,26);
% ss1 = bose(7,1,37); ss2 = bose(7,1,37);
%% parametros iniciales
energia1 = eye(max(ss1),length(ss1));
energia1 = energia1(:,ss1);
energia2 = eye(max(ss2),length(ss2));
energia2 = energia2(:,ss2);
comparador = zeros(max(ss1)+2*(max(ss2)-1),length(ss1)+2*(length(ss2)-1));
coincidencias = zeros(max(ss1)+max(ss2)-1,length(ss1)+length(ss2)-1);
%% calculo de la correlacion
comparador(max(ss2)+(0:max(ss1)-1),length(ss2)+(0:length(ss1)-1))=energia1;
for fila = 0:max(ss1)+max(ss2)-2
    for columna = 0:length(ss1)+length(ss2)-2
        coincidencias(fila+1,columna+1)=sum(sum(comparador(fila+(1:max( ...
            ss2)),columna+(1:length(ss2)))==energia2 & energia2~=0));
    end
end
GC = figure;
bar3(coincidencias)
end