function GCR = resta(sonar_sequence)
% Calculo del conjunto resta
restai = repmat(1:length(sonar_sequence),length(sonar_sequence),1)-...
    (repmat(1:length(sonar_sequence),length(sonar_sequence),1))';
restafi = repmat(sonar_sequence,length(sonar_sequence),1)-...
    (repmat(sonar_sequence,length(sonar_sequence),1))';
restai = restai(:);
restafi = restafi(:);
restafi = mod(restafi,length(sonar_sequence)-1);
restafi(restafi==0) = length(sonar_sequence)-1;
% Grafica del conjunto resta
GCR = figure;
plot(restai,restafi,'ro','markersize',2,'markerface','r')
% Configuracion de parametros del grafico
set(gca,'YDir','reverse')
axis equal
axis([min(restai)-.5 max(restai)+.5 min(restafi)-.5 max(restafi)+.5])