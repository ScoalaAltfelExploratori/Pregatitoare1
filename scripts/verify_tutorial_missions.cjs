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

function verifyRide(frames, id, from, to, startX) {
  position(frames[0],id,startX,146,1);
  const hidden=frames.findIndex(f=>f[id][2]===0);
  assert.ok(hidden>0, id+' must visibly board');
  position(frames[hidden],'p1_taxi',from,194);
  position(frames[hidden],id,startX,194,0);
  const onboard=frames.findIndex((f,i)=>i>hidden && f[id][2]>0);
  assert.ok(onboard>hidden && frames.slice(hidden,onboard).some(f=>
    Math.abs(f.p1_taxi[0]-from)>12 && Math.abs(f.p1_taxi[0]-to)>12), id+' must ride hidden');
  position(frames[onboard],'p1_taxi',to,194);
  assert.equal(frames[onboard][id][0],startX+to-from);
  position(frames.at(-1),id,startX+to-from,122,1);
}

function verifyBus(frames, stage) {
  const end=frames.at(-1), bus='p1_autobuz', ana='p1_ana', dan='p1_dan';
  position(frames[0],bus,60,300);
  position(frames[0],ana,228,204,1);
  if(stage==='solutie') {
    position(end,bus,204,300); position(end,ana,228,204,1);
    return;
  }
  for(const id of [ana,dan]) {
    if(id===dan && !end[dan])continue;
    const x=id===ana?228:156;
    const board=frames.findIndex(f=>f[id][2]===0);
    assert.ok(board>0,id+' boards');
    position(frames[board],id,x,228,0);
    position(frames[board],bus,204,300);
    if(stage==='atelier') {
      position(end,bus,204,300);
      position(end,id,x,228,0);
      continue;
    }
    const arrival=id===ana?396:300;
    const out=frames.findIndex((f,i)=>i>board && f[id][2]>0);
    assert.ok(out>board,id+' gets off');
    position(frames[out],bus,arrival,300);
    position(frames[out],id,x+arrival-204,228);
    position(end,id,x+arrival-204,204,1);
    if(id===dan) position(frames[out],ana,228,228,0);
  }
  if(stage!=='atelier') position(end,bus,stage.startsWith('rezerva')?60:396,300);
}

async function verifyMission(page, lesson, variant) {
  const n=['atelier','puzzle','rezerva-1','rezerva-2'].indexOf(variant);
  const run=await perform(page,'#go'), end=run.at(-1);
  const tap=id=>perform(page,'#'+id);
  if(lesson===0) {
    position(run[0],'p1_taxi',60,194);
    const twoPassengers=variant==='puzzle' || Boolean(variant?.startsWith('rezerva-'));
    assert.equal(Boolean(run[0].p1_luca),twoPassengers || variant==='start-luca');
    if(twoPassengers) position(run[0],'p1_luca',401,146,1);
    let frames=run;
    if(!variant || variant==='jumatate') {
      position(end,'p1_taxi',180,194);
      position(end,'p1_mara',157,146,1);
      const boarding=await tap('p1_mara');
      position(boarding.at(-1),'p1_taxi',180,194);
      position(boarding.at(-1),'p1_mara',157,194,0);
      if(!variant) return;
      frames=[...run,...boarding,...await tap('p1_taxi')];
    }
    verifyRide(frames,'p1_mara',180,372,157);
    if(twoPassengers) {
      if(variant.startsWith('rezerva-')) {
        position(end,'p1_luca',401,146,1);
        position(end,'p1_taxi',372,194);
        frames=[...run,...await tap('p1_luca')];
      }
      verifyRide(frames,'p1_luca',372,180,401);
      const maraOff=frames.findIndex(f=>f.p1_mara[0]===349 && f.p1_mara[1]===122 && f.p1_mara[2]===1);
      assert.ok(maraOff>=0 && maraOff<frames.findIndex(f=>f.p1_luca[2]===0));
      position(frames.at(-1),'p1_mara',349,122,1);
    }
    const emptyReturn=['retur','start-luca','puzzle','rezerva-1','rezerva-2'].includes(variant);
    position(frames.at(-1),'p1_taxi',emptyReturn?60:372,194);
  }
  if(lesson===1) {
    verifyBus(run,variant);
    if(variant==='rezerva-2') {
      const bell=await tap('p1_scoala');
      position(bell.at(-1),'p1_ana',420,204,0);
      position(bell.at(-1),'p1_dan',252,204,0);
      position(bell.at(-1),'p1_autobuz',60,300);
    }
  }
  if(lesson===2) {
    if(variant!=='solutie') assert.ok(run.some(f=>f.p1_caine[0]>f.p1_iepure[0]));
    const [winner,other] = n>0 || variant==='solutie' ? ['p1_iepure','p1_caine'] : ['p1_caine','p1_iepure'];
    assert.ok(run.some(f=>f[winner][0]===228 && f[other][0]<228), winner+' should finish first');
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

module.exports={verifyMission,verifyBus};
