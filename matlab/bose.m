function bosess = bose(p,r,alphap)
%% algunos ejemplos que pueden usarse
% p = 7; r = 1; alphap = 37;
% p = 3; r = 4; alphap = 1091;
% p = 13; r = 1; alphap = 71;
% p = 5; r = 2; alphap = 271;
% p = 17; r = 2; alphap = 2323;
%% construccion de todos los elementos que genera alpha
fieldalpha = gftuple(mod(alphap*linspace(1,p^(2*r)-1, ...
    p^(2*r)-1),p^(2*r)-1)',2*r,p);
%% construccion de todos los elementos que genera beta
fieldbeta = gftuple([-1,mod((p^r+1)*linspace(1,p^r-1,p^r-1), ...
    p^(2*r)-1)]',2*r,p);
%% construccion del conjunto bose
cont = 1;
bos = zeros(1,p^r-1);
for i = 1:p^(2*r)-1
   b=find(prod(mod(fieldalpha(i,:)-fieldalpha(1,:),p)==fieldbeta,2)==1,1);
   if isempty(b) == 0
       bos(cont) = i;
       cont = cont+1;
   end
end
%% construccion de la bose
[~,b] = sort(mod(bos,p^r+1));
bosess = floor(bos(b)/(p^r+1));
bosess(bosess==0) = p^r-1;
end