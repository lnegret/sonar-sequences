function triangulo(sonarsequence)
n=length(sonarsequence);
%% generacion del triangulo
T=zeros(n,n);
T(:,1)=sonarsequence;
T(2:end,2)=sonarsequence(2:end)-sonarsequence(1:end-1);
T(3:end,3)=T(3:end,2)+T(2:end-1,2);
for i=1:n-3
T(i+3:n,i+3)=T(i+3:n,i+2)+T(i+2:n-1,i+2)-T(i+2:n-1,i+1);
end
%% para que aparezca la piramide
espacio=n;
for j=1:n
    fprintf(num2str(j-1))
    for i=espacio:-1:1
        fprintf(' ')
    end
    fprintf('%6d',T(j:n,j));%debe ser el doble del inclremento del espacio
    fprintf('\n')
    espacio=espacio+3;
end
%
