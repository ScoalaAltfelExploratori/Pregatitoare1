// Check what a pupil sees when running a mission from its imported project.
const assert = require('node:assert/strict');

async function perform(page, selector) {
  await page.evaluate(()=>{window.tutorialFrames.length=0;});
  await page.locator(selector).click();
  await page.waitForFunction(()=>window.tutorialFrames.some(f=>f.running) ||
    (window.tutorialFrames.length>1 && JSON.stringify(window.tutorialFrames[0])!==JSON.stringify(window.tutorialFrames.at(-1))));
  await page.waitForFunction(()=>document.querySelector('#go.on'));
  return page.evaluate(()=>window.tutorialFrames.slice());
}

function lineOrder(frames) {
  return frames.map(f=>f.text).filter((line,i,lines)=>line && line!==lines[i-1]);
}

function visits(frames,id,x,y) {
  const match=frames.map(f=>f[id]?.[0]===x && f[id][1]===y);
  return match.filter((v,i)=>v && !match[i-1]).length;
}

function position(frame,id,...expected) {
  assert.deepEqual(frame[id]?.slice(0,expected.length),expected,id);
}

function taxiPauses(frames) {
  const stops=[];
  let lastX, stationary=0;
  for (const frame of frames) {
    const [x,y]=frame.p1_taxi;
    assert.equal(y,170);
    stationary=x===lastX ? stationary+1 : 1;
    if(stationary===8 && (x===288 || x===360)) stops.push(x);
    lastX=x;
  }
  return stops;
}

async function verifyMission(page, lesson, variant) {
  const n=['atelier','puzzle','rezerva-1','rezerva-2'].indexOf(variant);
  const run=await perform(page,'#go'), end=run.at(-1);
  const tap=id=>perform(page,'#'+id);
  if(lesson===0) {
    if(variant==='jumatate') {
      position(end,'p1_taxi',288,170);
    } else if(variant==='atelier') {
      assert.equal(taxiPauses(run)[0],288);
      position(end,'p1_taxi',360,170);
    } else {
      const expected=variant==='retur' ? [288,360] : [288,360,288];
      assert.deepEqual(taxiPauses(run),expected);
      position(end,'p1_taxi',216,170);
    }
    if(variant.startsWith('rezerva-')) {
      const express=await tap('p1_taxi');
      assert.deepEqual(taxiPauses(express),variant==='rezerva-1' ? [360] : [360,360]);
      position(express.at(-1),'p1_taxi',216,170);
    }
  }
  if(lesson===1) {
    position(end,'p1_autobuz',[204,348,108,108][n],240);
    for(const [id,x] of [['p1_ana',187],['p1_dan',222]]) {
      const boarding=run.findIndex(f=>f[id][2]===0);
      assert.ok(boarding>0);
      position(run[boarding],'p1_autobuz',204,240);
      position(run[boarding],id,x,240,0);
      if(n===0) position(end,id,x,240,0);
      else {
        const alighting=run.slice(boarding).find(f=>f[id][2]>0);
        position(alighting,'p1_autobuz',348,240);
        position(end,id,x+144,168,1);
      }
    }
    if(n===3) {
      const bell=await tap('p1_scoala');
      position(bell.at(-1),'p1_ana',331,144,0);
      position(bell.at(-1),'p1_dan',366,144,0);
      position(bell.at(-1),'p1_autobuz',108,240);
    }
  }
  if(lesson===2) {
    assert.ok(run.some(f=>f.p1_caine[0]>f.p1_iepure[0]));
    if(n>0) assert.ok(run.some(f=>f.p1_iepure[0]===228 && f.p1_caine[0]<228));
    position(end,'p1_caine',228,168);position(end,'p1_iepure',228,264);
    if(n>=2) position((await tap('p1_iepure')).at(-1),'p1_iepure',84,264);
    if(n===3) {
      const brake=await tap('p1_caine');
      assert.ok(visits(brake,'p1_caine',180,168));position(brake.at(-1),'p1_caine',228,168);
    }
  }
  if(lesson===3) {
    assert.ok(run.some(f=>f.p1_soare[1]===96 && f.p1_soare[2]===0));
    position(end,'p1_soare',300,n===0?96:48,n===0?0:1);
    if(n>=2) assert.ok(run.filter(f=>f.p1_soare[1]===72).length>=8);
    if(n===3) position((await tap('p1_barca')).at(-1),'p1_barca',300,164);
  }
  if(lesson===4) {
    assert.ok(run.some(f=>f.p2_luna?.[1]===144));assert.ok(run.some(f=>f.p2_luna?.[1]===96));
    if(n>0) {
      assert.ok(end.p3_fotograf);
      const line=n===3?'Două poze!':'Am poza!';
      assert.deepEqual(lineOrder(run),[line]);
      if(n>=2) {
        const replay=await tap('p3_fotograf');
        assert.ok(replay.some(f=>f.p1_soare?.[2]===1));assert.deepEqual(lineOrder(replay),[line]);
      }
    }
  }
  if(lesson===5) {
    assert.ok(run.some(f=>f.p1_broasca[2]===0));assert.equal(end.p1_broasca[2],1);
    position(end,'p1_liliac',n===0?204:108,96);
    if(n===0) position((await tap('p1_liliac')).at(-1),'p1_liliac',108,96);
    if(n>=2) {
      assert.equal((await tap('p1_broasca')).at(-1).p1_broasca[2],0);
      const safe=await tap('p1_liliac');assert.equal(safe.at(-1).p1_broasca[2],1);
      if(n===3) assert.ok(safe.some(f=>f.p1_pasare[1]<144));
    }
  }
  if(lesson===6) {
    if(n===0) assert.equal(visits(run,'p1_minge',240,264),2);
    else for(const x of [240,264,288]) assert.equal(visits(run,'p1_minge',x,264),1);
    position(end,'p1_minge',n===0?240:312,216);
    if(n>=2) {
      const back=await tap('p1_minge');
      for(const x of [312,288,264]) assert.ok(visits(back,'p1_minge',x,264));
      position(back.at(-1),'p1_minge',240,216);
    }
  }
  if(lesson===7) {
    assert.equal(visits(run,'p1_broasca',264,240),3);
    position(end,'p1_broasca',216,240);
    if(n>0) {
      assert.equal(visits(run,'p1_iepure',360,240),3);position(end,'p1_iepure',408,240);
      assert.ok(run.every(f=>Math.abs(f.p1_iepure[0]+f.p1_broasca[0]-624)<=4));
      assert.ok(run.some(f=>f.p1_iepure[1]<235 && f.p1_broasca[1]<235));
    }
    if(n>=2) {
      const solo=await tap('p1_broasca');
      assert.ok(solo.some(f=>f.p1_broasca[1]<240));
      const reply=n===2?await tap('p1_iepure'):solo;
      assert.ok(reply.some(f=>f.p1_iepure[1]<240));
    }
  }
  if(lesson===8) {
    position(end,'p1_caine',144,228);position(end,'p1_iepure',240,228);
    assert.deepEqual(lineOrder(run),n===0?['Salut!','Bună!']:['Pasezi?','Prinde!']);
    if(n>0) {
      position(end,'p1_minge',144,253);
      assert.ok(run.some(f=>f.text==='Prinde!' && f.p1_minge[0]===240));
    }
    if(n===3) position((await tap('p1_minge')).at(-1),'p1_minge',240,253);
  }
  if(lesson===9) {
    const lines=['Jucăm?','Da!','Hai!','La minge!'];
    assert.deepEqual(lineOrder(run),lines);
    if(n>0) {
      assert.equal(visits(run,'p2_baschet',216,264),2);position(end,'p2_baschet',216,216);
    }
    if(n>=2) {
      const shot=await tap('p2_baschet');assert.ok(visits(shot,'p2_baschet',216,168));
      position(shot.at(-1),'p2_baschet',216,216);
    }
    if(n===3) assert.deepEqual(lineOrder(await tap('p2_antrenor')),lines);
  }
}

module.exports={verifyMission};
