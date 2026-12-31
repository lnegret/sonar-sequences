function raiz = alpha(p,r)
conjunto = 1:p^(2*r)-1;
raiz = conjunto(gcd(conjunto,p^(2*r)-1)==1);
end