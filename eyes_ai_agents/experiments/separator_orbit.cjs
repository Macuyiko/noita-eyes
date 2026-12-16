function orbitFit(bits,cipher){
  const n=bits.length;
  for(let size=1;size<=83;size++)for(const ring of (size%2===0?[false,true]:[false]))for(const flip of [0,1]){
    const move=[0,1].map(()=>Uint8Array.from({length:size},(_,i)=>i));
    for(let i=0;i<(ring?size:size-1);i++){
      const side=(i%2)^flip,j=(i+1)%size;
      move[side][i]=j;move[side][j]=i;
    }
    const deck=[Uint8Array.from({length:size},(_,i)=>i)];
    const positions=[deck[0]];
    for(let t=0;t<n-1;t++){
      const next=move[bits[t]].map(h=>deck[t][h]);
      const inverse=new Uint8Array(size);
      next.forEach((v,i)=>inverse[v]=i);
      deck.push(next);positions.push(inverse);
    }
    for(let h=0;h<size;h++){
      const reserve=move[1][h];
      if(reserve===h)continue;
      const cardSlot=new Map(), slotCard=new Map();
      let valid=true;
      for(let i=0;i<n;i++)if(bits[i]){
        const slot=deck[i][h],card=cipher[i];
        if((slotCard.has(slot)&&slotCard.get(slot)!==card)||(cardSlot.has(card)&&cardSlot.get(card)!==slot)){valid=false;break;}
        slotCard.set(slot,card);cardSlot.set(card,slot);
      }
      if(!valid)continue;
      const ordinary=new Set();
      for(let i=0;i<n;i++)if(!bits[i]&&cardSlot.has(cipher[i])){
        const pos=positions[i][cardSlot.get(cipher[i])];
        ordinary.add(pos);
        if(pos===h||pos===reserve||move[0][pos]===h||ordinary.has(move[0][pos])){valid=false;break;}
      }
      if(valid)return {size,ring,flip,separatorHead:h};
    }
  }
  return null;
}
module.exports=orbitFit;
