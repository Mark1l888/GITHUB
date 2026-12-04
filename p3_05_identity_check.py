"""Deterministic (no RNG) check of the isotropic-direction identity used for E[phi-hat], n=3 (d=2 subspace), equispaced-angle quadrature (exact for trig. polynomials of degree<=4)."""
import numpy as np
n=3; d=n-1
I=np.eye(n); Q=I-np.ones((n,n))/n
L=np.zeros((n,n)); 
for t in range(1,n): L[t,t-1]=1
Sigma=np.array([[1.0,0.5,0.2],[0.5,1.3,0.4],[0.2,0.4,0.9]])  # arbitrary SPD, fixed
w,V=np.linalg.eigh(Q); E=V[:,w>0.5]   # orthonormal basis of 1-perp
def closed(B):
    Bt=Q@B@Q; St=Q@Sigma@Q
    t1=np.trace(Q@B@Q@Sigma); t2=np.trace(Q@(B@Q@Sigma)@Q)/d; t3=np.trace(Q@(Sigma@Q@B)@Q)/d
    t4=(np.trace(Bt)*np.trace(St)+np.trace(Bt@St)+np.trace(Bt@St.T))/(d*(d+2))
    return t1-t2-t3+t4
def quad(B,m=64):
    acc=0
    for j in range(m):
        th=2*np.pi*j/m; u=E@np.array([np.cos(th),np.sin(th)])
        M=Q-np.outer(u,u)
        acc+=np.trace(M@B@M@Sigma)
    return acc/m
for name,B in (("L",L),("I",I)):
    print(name, closed(B), quad(B), abs(closed(B)-quad(B)))
