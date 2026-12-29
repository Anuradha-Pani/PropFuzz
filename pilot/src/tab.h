typedef struct{int op,val;}Site; typedef struct{int site,op,val,fn;}Mut;
typedef int(*Entry)(const int*,const char*,const char*);
extern const int NS,NM,NF,NV,NC; extern const Site sites[]; extern const Mut muts[]; extern Entry vers[];
