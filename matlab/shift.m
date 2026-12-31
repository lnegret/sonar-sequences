function shiftss = shift(p,r,alphap,betap)
%% algunos ejemplos que pueden usarse
% p = 7; r = 2; alphap = 29; betap = 250;
% p = 3; r = 3; alphap = 79; betap = 308;
% p = 2; r = 5; alphap = 710; betap = 429;
% p = 11; r = 1; alphap = 43; betap = 84;
% p = 13; r = 2; alphap = 27569; betap = 11050;
%% construccion de todos los elementos que genera alpha
fieldalpha=gftuple(mod(alphap*linspace(1,p^(2*r)-1,p^(2*r)-1), ...
    p^(2*r)-1)',2*r,p);
%% construccion de todos los elementos que genera beta
fieldbeta=gftuple(mod(betap*linspace(1,p^r-1,p^r-1),p^(2*r)-1)',2*r,p);
%% construccion de la shift
shiftss=zeros(1,p^r);
if mod(p,2) == 0
    for i = 1:p^r
        shiftss(i)=find(prod(mod(fieldalpha(mod(i*p^r,p^(2*r)-1),:)+...
            fieldalpha(i,:),p)==fieldbeta,2)==1);
    end
else
    for i = -(p^r-1)/2:(p^r-1)/2
        if i == 0
            shiftss((p^r+1)/2)=find(prod(mod(2*fieldalpha(p^(2*r)-1,:)...
                ,p)==fieldbeta,2)==1);
            continue
        end
        shiftss(i+(p^r+1)/2)=find(prod(mod(fieldalpha(mod(i*p^r,p^(2*r)...
            -1),:)+fieldalpha(mod(i,p^(2*r)-1),:),p)==fieldbeta,2)==1);
    end
end
end