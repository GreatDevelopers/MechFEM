package org.mechfem.android;

import android.Manifest;
import android.content.pm.PackageManager;
import android.view.View;
import android.view.MotionEvent;
import android.view.InputDevice;
import android.os.SystemClock;
import androidx.test.platform.app.InstrumentationRegistry;
import org.json.JSONArray;
import android.view.ViewGroup;
import android.webkit.WebView;
import androidx.test.core.app.ActivityScenario;
import androidx.test.ext.junit.runners.AndroidJUnit4;
import org.junit.Test;
import org.junit.runner.RunWith;

import java.util.concurrent.CountDownLatch;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicReference;
import static org.junit.Assert.*;

/** Exercises actual packaged assets, Android WebView and Python worker, not a mock. */
@RunWith(AndroidJUnit4.class)
public class NativeAcceptanceTest {
    private static WebView web(View view) {
        if (view instanceof WebView) return (WebView)view;
        if (view instanceof ViewGroup) {
            ViewGroup group=(ViewGroup)view;
            for (int i=0;i<group.getChildCount();i++) {
                WebView found=web(group.getChildAt(i));
                if (found!=null) return found;
            }
        }
        return null;
    }

    private static String evaluate(ActivityScenario<MainActivity> scenario,String script) throws Exception {
        CountDownLatch done=new CountDownLatch(1);
        AtomicReference<String> result=new AtomicReference<>();
        scenario.onActivity(activity->{
            WebView web=web(activity.findViewById(android.R.id.content));
            assertNotNull(web);
            web.evaluateJavascript(script,value->{result.set(value);done.countDown();});
        });
        assertTrue("WebView evaluation timed out",done.await(15,TimeUnit.SECONDS));
        return result.get();
    }

    private static String awaitResult(ActivityScenario<MainActivity> scenario,String expression,long ms) throws Exception {
        long end=android.os.SystemClock.elapsedRealtime()+ms;
        String value=null;
        do {
            value=evaluate(scenario,expression);
            if(value!=null && !value.equals("null") && !value.equals("false") && !value.equals("\"pending\""))return value;
            Thread.sleep(250);
        }while(android.os.SystemClock.elapsedRealtime()<end);
        fail("WebView result not ready: "+value);
        return value;
    }

    @Test public void actualBilingualUiAndPythonBridge() throws Exception {
        try(ActivityScenario<MainActivity> scenario=ActivityScenario.launch(MainActivity.class)) {
            scenario.onActivity(activity->{
                WebView w=web(activity.findViewById(android.R.id.content));
                assertNotNull(w);
                assertTrue(w.getSettings().getBlockNetworkLoads());
                assertFalse(w.getSettings().getAllowFileAccess());
                assertEquals(PackageManager.PERMISSION_DENIED,activity.checkSelfPermission(Manifest.permission.INTERNET));
            });
            assertEquals("true",awaitResult(scenario,
                "typeof engine==='function' && typeof solve==='function' && !!document.getElementById('verification')",60000));
            evaluate(scenario,"window.__mfemNative='pending'; (async()=>{try{"+
                "const welcome=document.getElementById('welcome');if(welcome&&welcome.open)document.getElementById('begin').click();"+
                "const data=model('beam',[node(0,0,3),node(2,0,0,0,-10)],[bar(0,1)]);"+
                "if(Math.abs(solve(data).peaks.stress-25)>1e-6)throw Error('stress');"+
                "const evidence=await engine({action:'verification',case:'cantilever-tip'});"+
                "if(evidence.rows.length!==4||evidence.rows.slice(0,3).some(r=>r.status!=='pass')||evidence.rows[3].status!=='unsupported')throw Error('verification');"+
                "const modal=await engine({action:'modal',model:data,rho:7850});"+
                "if(!modal.hz.length||!(modal.hz[0]>0))throw Error('modal');"+
                "window.__mfemNative='passed';"+
                "}catch(e){window.__mfemNative='failed:'+e.message;}})();true");
            assertEquals("\"passed\"",awaitResult(scenario,"window.__mfemNative",90000));
            String originalLanguage=evaluate(scenario,"document.documentElement.lang");
            String targetLanguage=originalLanguage.equals("\"en\"")?"fa":"en";
            evaluate(scenario,"document.getElementById('language').click();true");
            assertEquals("true",awaitResult(scenario,
                "document.documentElement.lang==='"+targetLanguage+"' && typeof engine==='function' && !!document.getElementById('verification')",60000));
        }
    }
    /** A real pointer gesture over an input (not a programmatic scroll). */
    @Test public void actualLoadTableVerticalSwipe() throws Exception {
        try(ActivityScenario<MainActivity> scenario=ActivityScenario.launch(MainActivity.class)) {
            assertEquals("true",awaitResult(scenario,
                "typeof solve==='function' && !!document.getElementById('loadCases')",60000));
            evaluate(scenario,"(()=>{const w=document.getElementById('welcome');if(w&&w.open)document.getElementById('begin').click();"+
                "replace(model('beam',Array.from({length:18},(_,i)=>node(i,0,i===0?1:i===17?2:0)),Array.from({length:17},(_,i)=>bar(i,i+1))));"+
                "document.getElementById('loadCases').click();return true})()");
            assertEquals("true",awaitResult(scenario,"document.getElementById('loadCasesDialog').open",15000));
            evaluate(scenario,"(()=>{let d=document.getElementById('loadCasesDialog');d.querySelector('input[type=number]').scrollIntoView({block:'center',inline:'nearest',behavior:'auto'});return true})()");
            Thread.sleep(500);
            JSONArray geom=new JSONArray(evaluate(scenario,"(()=>{let d=document.getElementById('loadCasesDialog'),r=d.querySelector('input[type=number]').getBoundingClientRect(),b=d.getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2,Math.min(100,r.top+r.height/2-b.top-8),devicePixelRatio,d.scrollTop,d.scrollHeight-d.clientHeight]})()"));
            assertTrue("Modal must overflow",geom.getDouble(5)>0);
            assertTrue("Sufficient gesture distance",geom.getDouble(2)>=35);
            final int[] location=new int[2];
            scenario.onActivity(a->web(a.findViewById(android.R.id.content)).getLocationOnScreen(location));
            float x=(float)(location[0]+geom.getDouble(0)*geom.getDouble(3));
            float y=(float)(location[1]+geom.getDouble(1)*geom.getDouble(3));
            float dy=(float)(geom.getDouble(2)*geom.getDouble(3));
            long down=SystemClock.uptimeMillis();
            for(int i=0;i<=8;i++) {
                MotionEvent e=MotionEvent.obtain(down,SystemClock.uptimeMillis(),i==0?MotionEvent.ACTION_DOWN:MotionEvent.ACTION_MOVE,x,y-dy*i/8f,0);
                e.setSource(InputDevice.SOURCE_TOUCHSCREEN);
                InstrumentationRegistry.getInstrumentation().sendPointerSync(e);e.recycle();Thread.sleep(24);
            }
            MotionEvent up=MotionEvent.obtain(down,SystemClock.uptimeMillis(),MotionEvent.ACTION_UP,x,y-dy,0);
            up.setSource(InputDevice.SOURCE_TOUCHSCREEN);InstrumentationRegistry.getInstrumentation().sendPointerSync(up);up.recycle();
            assertEquals("true",awaitResult(scenario,"document.getElementById('loadCasesDialog').scrollTop>"+geom.getDouble(4),10000));
        }
    }

    /** Wide numeric tables must still pan horizontally on an older WebView. */
    @Test public void actualLoadTableHorizontalSwipe() throws Exception {
        try(ActivityScenario<MainActivity> scenario=ActivityScenario.launch(MainActivity.class)) {
            assertEquals("true",awaitResult(scenario,
                "typeof solve==='function' && document.body.classList.contains('android-app')",60000));
            assertEquals("true",evaluate(scenario,"(()=>{const w=document.getElementById('welcome');if(w&&w.open)document.getElementById('begin').click();"+
                "replace(model('beam',[node(0,0,1),node(2,0,0,0,-10),node(4,0,2)],[bar(0,1),bar(1,2)]));"+
                "document.getElementById('loadCases').click();for(let i=0;i<6;i++)document.getElementById('lcAddCase').click();return document.getElementById('loadCasesDialog').open})()"));
            evaluate(scenario,"(()=>{const t=document.querySelector('#lcFactors .scrollTable');t.querySelector('thead').scrollIntoView({block:'center',inline:'nearest',behavior:'auto'});t.scrollLeft=0;return true})()");
            Thread.sleep(500);
            JSONArray geom=new JSONArray(evaluate(scenario,"(()=>{const t=document.querySelector('#lcFactors .scrollTable'),r=t.getBoundingClientRect(),b=t.closest('dialog').getBoundingClientRect();return [r.right-22,Math.max(b.top+12,Math.min(r.top+20,b.bottom-12)),Math.min(160,r.width-42),devicePixelRatio,t.scrollWidth-t.clientWidth]})()"));
            assertTrue("Wide factors table must overflow",geom.getDouble(4)>25);
            final int[] location=new int[2];
            scenario.onActivity(a->web(a.findViewById(android.R.id.content)).getLocationOnScreen(location));
            float x=(float)(location[0]+geom.getDouble(0)*geom.getDouble(3));
            float y=(float)(location[1]+geom.getDouble(1)*geom.getDouble(3));
            float dx=(float)(geom.getDouble(2)*geom.getDouble(3));
            long down=SystemClock.uptimeMillis();
            for(int i=0;i<=8;i++) {
                MotionEvent e=MotionEvent.obtain(down,SystemClock.uptimeMillis(),i==0?MotionEvent.ACTION_DOWN:MotionEvent.ACTION_MOVE,x-dx*i/8f,y,0);
                e.setSource(InputDevice.SOURCE_TOUCHSCREEN);InstrumentationRegistry.getInstrumentation().sendPointerSync(e);e.recycle();Thread.sleep(24);
            }
            MotionEvent up=MotionEvent.obtain(down,SystemClock.uptimeMillis(),MotionEvent.ACTION_UP,x-dx,y,0);
            up.setSource(InputDevice.SOURCE_TOUCHSCREEN);InstrumentationRegistry.getInstrumentation().sendPointerSync(up);up.recycle();
            assertEquals("true",awaitResult(scenario,"document.querySelector('#lcFactors .scrollTable').scrollLeft>0",10000));
        }
    }

}
