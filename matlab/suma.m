function GCS = suma(sonar_sequence)
% Calculo del conjunto suma
sumai = triu(repmat(1:length(sonar_sequence),length(sonar_sequence),1)+...
    (repmat(1:length(sonar_sequence),length(sonar_sequence),1))');
sumafi = triu(repmat(sonar_sequence,length(sonar_sequence),1)+...
    (repmat(sonar_sequence,length(sonar_sequence),1))');
sumai = sumai(:);
sumafi = sumafi(:);
pos = find(sumai~=0);
sumai = sumai(pos);
length(sumai)
sumafi = mod(sumafi(pos),length(sonar_sequence)-1);
sumafi(sumafi==0) = length(sonar_sequence)-1;
% Grafica del conjunto suma
GCS = figure;
plot(sumai,sumafi,'ro','markersize',2,'markerface','r')
% Configuracion de parametros del grafico
set(gca,'YDir','reverse')
axis equal
axis([min(sumai)-.5 max(sumai)+.5 min(sumafi)-.5 max(sumafi)+.5])