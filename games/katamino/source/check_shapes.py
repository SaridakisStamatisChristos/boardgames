SHAPES={
'F':[(1,0),(2,0),(0,1),(1,1),(1,2)],
'I':[(0,0),(0,1),(0,2),(0,3),(0,4)],
'L':[(0,0),(0,1),(0,2),(0,3),(1,3)],
'N':[(0,0),(0,1),(1,1),(1,2),(1,3)],
'P':[(0,0),(1,0),(0,1),(1,1),(0,2)],
'T':[(0,0),(1,0),(2,0),(1,1),(1,2)],
'U':[(0,0),(2,0),(0,1),(1,1),(2,1)],
'V':[(0,0),(0,1),(0,2),(1,2),(2,2)],
'W':[(0,0),(0,1),(1,1),(1,2),(2,2)],
'X':[(1,0),(0,1),(1,1),(2,1),(1,2)],
'Y':[(0,0),(0,1),(0,2),(0,3),(1,1)],
'Z':[(0,0),(1,0),(1,1),(1,2),(2,2)]
}
def transforms(c):
 o=set()
 for flip in range(2):
  for rot in range(4):
   arr=[(-x if flip else x,y) for x,y in c]
   for _ in range(rot): arr=[(-y,x) for x,y in arr]
   a=min(x for x,y in arr);b=min(y for x,y in arr)
   o.add(tuple(sorted((x-a,y-b) for x,y in arr)))
 return o
for k,v in SHAPES.items():print(k,len(transforms(v)))
print('unique:',len({min(transforms(v)) for v in SHAPES.values()}))
