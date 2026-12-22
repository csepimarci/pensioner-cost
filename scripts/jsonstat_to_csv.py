import json,sys,itertools,csv
# usage: js2csv.py in.json out.csv  -> tidy rows with labels
j=json.load(open(sys.argv[1]));dims=j['id'];size=j['size'];D=j['dimension']
cats=[]
for d in dims:
    idx=D[d]['category']['index'];lab=D[d]['category'].get('label',{})
    order=sorted(idx,key=lambda k:idx[k]);cats.append([(k,lab.get(k,k)) for k in order])
vals=j['value'];st=j.get('status',{})
w=csv.writer(open(sys.argv[2],'w',newline=''));w.writerow(dims+[d+'_label' for d in dims]+['value','flag'])
mult=[1]*len(dims)
for i in range(len(dims)-2,-1,-1):mult[i]=mult[i+1]*size[i+1]
n=0
for combo in itertools.product(*[range(s) for s in size]):
    k=str(sum(c*m for c,m in zip(combo,mult)))
    if k in vals:
        w.writerow([cats[i][c][0] for i,c in enumerate(combo)]+[cats[i][c][1] for i,c in enumerate(combo)]+[vals[k],st.get(k,'')]);n+=1
print(sys.argv[1].split('/')[-1],n,'rows')
