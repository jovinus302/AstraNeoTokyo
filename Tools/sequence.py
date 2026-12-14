"""Build the one-take market-to-skyline camera in Unreal's Sequencer.

The waypoints are in seconds, metres, degrees and mm on a 36 x 20.25 mm filmback.
Keep the lens in the gutter until it is above the roofs of the moving taxis.
"""

DIR = "/Game/Astra/Film"
NAME = "LastTrain"
RATE = 24
END = 60*RATE

#      s       x      y      z     pitch   yaw   bank   lens
MARKS = [
    ( 0.0, -31.57, -3.27,   .158,  1.35,  9.86,  .00, 23.4),
    ( 2.4, -30.25, -3.28,   .174,  1.58,  9.04,  .07, 23.6),
    ( 5.5, -27.30, -3.34,   .373,  2.85,  7.34,  .12, 23.8),
    ( 9.5, -23.21, -3.41,  1.274,  4.64,  1.62,  .00, 23.6),
    (12.5, -20.79, -3.56,  1.583,  3.32,-15.50, -.42, 24.5),
    (14.7, -18.86, -3.68,  1.623,  1.88,-28.50, -.29, 25.4),
    (16.5, -15.72, -3.70,  1.654,  2.37,-19.82,  .24, 24.9),
    (19.0,  -6.29, -3.58,  1.808,  4.67,  1.20,  .58, 22.9),
    (21.5,   6.00, -2.86,  2.749,  7.40,  4.98,  .17, 22.5),
    (24.5,  18.18,  -.95,  3.834, 13.04, -2.96, -.41, 22.0),
    (27.4,  23.48,  -.32,  4.632, 15.12,  3.72,  .18, 21.4),
    (29.5,  22.21,   .40,  5.119, 25.50,  6.54,  .59, 20.8),
    (31.5,  18.34,   .95,  7.168, 33.70,  3.20,  .44, 20.0),
    (33.5,  13.95,   .48, 13.669, 25.28, -1.94, -.38, 19.6),
    (35.8,   9.05,   .11, 26.162,  2.90, -5.43, -.83, 19.4),
    (38.4,   2.31,   .56, 45.729,-17.67, -6.19, -.67, 19.4),
    (40.4,  -4.72,  -.14, 69.775, -2.35, -2.41, -.37, 20.8),
    (41.6,  -8.94,  -.79, 83.201,  5.06, -1.40,  .17, 22.4),
    (42.8, -12.84, -1.45, 94.226, -4.79,  2.10,  .49, 23.8),
    (44.1, -17.13, -2.02,108.617,-22.92,  5.34,  .71, 24.1),
    (45.7, -22.62, -2.92,130.883,-37.59, 10.82, 1.64, 22.2),
    (47.3, -27.72, -3.42,161.075,-32.17, 19.51, 1.87, 20.9),
    (49.5, -33.97, -3.78,210.595,-20.73, 27.94, 1.08, 20.8),
    (53.3, -44.32, -3.30,268.364,-13.34, 31.56,  .07, 21.7),
    (56.9, -51.19, -1.53,299.846,-11.38, 33.26, -.14, 22.1),
    (59.4, -53.57, -1.05,304.217,-11.34, 33.59,  .00, 22.1),
    (60.0, -53.57, -1.05,304.217,-11.34, 33.59,  .00, 22.1)
]


# Seconds, focus in metres, aperture. A short lead on the opening removes
# hunting when the gutter fills the frame. Curves are shaped in dioptres.
LENS = [
    (0., .567, 3.8), (.48, .486, 3.74), (1.33, .941, 3.93), (2.77, 4.175, 4.43),
    (4.72, 14.8, 5.3), (7.91, 16.32, 5.6), (10.5, 8.73, 4.18),
    (12.57, 5.74, 3.34), (14.2, 4.023, 2.81), (15.8, 3.422, 2.83),
    (17.16, 6.86, 4.16), (19.3, 12.51, 5.6), (22.8, 18.7, 5.6),
    (25.43, 10.38, 4.83), (27.3, 4.331, 4.05), (28.9, 3.96, 3.99),
    (31.9, 16.71, 5.6), (36.7, 26.78, 5.6), (40.9, 23.68, 5.6),
    (46.6, 36.3, 5.6), (53.7, 104., 5.6), (60., 104., 5.6),
]
DIOPTRES = [(s,1./distance,stop) for s,distance,stop in LENS]


def spline(seconds,marks):
    """Shape-preserving Hermite curve. Flatten turning points to avoid overshoot."""
    n = next((i for i in range(1,len(marks)) if seconds<=marks[i][0]),len(marks)-1)
    a,b = marks[n-1:n+1]
    dt = b[0]-a[0]
    s = min(1.,max(0.,(seconds-a[0])/dt))

    def tangent(i,k):
        if i==0 or i==len(marks)-1:
            return 0.
        p,q,r = marks[i-1:i+2]
        before = (q[k]-p[k])/(q[0]-p[0])
        after = (r[k]-q[k])/(r[0]-q[0])
        if before*after<=0.:
            return 0.
        return 2.*before*after/(before+after)

    return [a[k] + (b[k]-a[k])*(3.-2.*s)*s*s +
            dt*s*(1.-s)*((1.-s)*tangent(n-1,k)-s*tangent(n,k))
            for k in range(1,len(a))]


def trajectory(seconds):
    return spline(seconds,MARKS)


def optics(seconds):
    power,stop=spline(seconds,DIOPTRES)
    return 100./power,stop


def build(u, editor, actors):
    path = DIR + "/" + NAME
    lib = u.EditorAssetLibrary
    if lib.does_asset_exist(path):
        seq = lib.load_asset(path)
        assert isinstance(seq,u.LevelSequence)
        for track in seq.get_tracks():
            seq.remove_track(track)
        # Removing a spawned actor can also remove its lamp or lens bindings.
        # Refresh proxies after every removal. The load order is not stable.
        pending=seq.get_bindings()
        while pending:
            count=len(pending)
            pending[-1].remove()
            pending=seq.get_bindings()
            assert len(pending)<count
    else:
        seq = u.AssetToolsHelpers.get_asset_tools().create_asset(
            NAME,DIR,u.LevelSequence,u.LevelSequenceFactoryNew())
    assert seq
    seq.set_display_rate(u.FrameRate(RATE,1))
    seq.set_playback_start(0)
    seq.set_playback_end(END)
    seq.set_view_range_start(-1.0)
    seq.set_view_range_end(61.0)
    seq.set_work_range_start(-2.0)
    seq.set_work_range_end(62.0)

    camera = actors.spawn_actor_from_class(u.CineCameraActor,u.Vector(-3157.,-327.,15.8))
    assert camera
    try:
        camera.set_actor_label("Last train   /   Continuous ascent")
        lens = camera.get_cine_camera_component()
        gate = lens.get_editor_property("filmback")
        gate.set_editor_property("sensor_width",36.)
        gate.set_editor_property("sensor_height",20.25)
        lens.set_editor_property("filmback",gate)
        lens.set_editor_property("current_focal_length",MARKS[0][-1])
        focus_cm,aperture = optics(0.)
        lens.set_editor_property("current_aperture",aperture)
        # A 72 degree shutter leaves readable detail on fast foreground lanterns.
        # Game vector blur stays off. MRQ uses this interval to integrate subframes.
        grade = lens.get_editor_property("post_process_settings")
        grade.set_editor_property("override_motion_blur_amount",True)
        grade.set_editor_property("motion_blur_amount",.20)
        lens.set_editor_property("post_process_settings",grade)
        lens.set_editor_property("post_process_blend_weight",1.)
        focus = lens.get_editor_property("focus_settings")
        focus.set_editor_property("focus_method",u.CameraFocusMethod.MANUAL)
        focus.set_editor_property("manual_focus_distance",focus_cm)
        focus.set_editor_property("smooth_focus_changes",False)
        lens.set_editor_property("focus_settings",focus)
        # The headless editor has no active Sequencer tab. Use the sequence-owned
        # factory to create a true spawnable with its own filmback and camera rig.
        rig = seq.add_spawnable_from_instance(camera)
        assert rig.is_valid()
        glass = seq.add_possessable(lens)
        glass.set_parent(rig)
        xf = rig.add_track(u.MovieScene3DTransformTrack).add_section()
        def make_channel(name):
            track = glass.add_track(u.MovieSceneFloatTrack)
            track.set_property_name_and_path(name.split(".")[-1],name)
            section = track.add_section()
            section.set_range(-48,END+48)
            return section.get_channels_by_type(u.MovieSceneScriptingFloatChannel)[0]

        f = make_channel("CurrentFocalLength")
        iris = make_channel("CurrentAperture")
        distance = make_channel("FocusSettings.ManualFocusDistance")
        xf.set_range(-48,END+48)
        axes = xf.get_channels_by_type(u.MovieSceneScriptingDoubleChannel)
        assert len(axes)>=9
        for channel in axes[6:9]:
            channel.set_default(1.)
        how = u.MovieSceneKeyInterpolation.LINEAR
        for index in range(0,END+1,4):
            x,y,z,pitch,yaw,bank,mm = trajectory(index/RATE)
            frame = u.FrameNumber(index)
            for channel,value in zip(axes,(x*100,y*100,z*100,bank,pitch,yaw)):
                channel.add_key(frame, value, interpolation=how)
            f.add_key(frame,mm,interpolation=how)
        # Sample the pull every frame to resolve the half-metre opening.
        for index in range(END+1):
            focus_cm,aperture = optics(index/RATE)
            frame = u.FrameNumber(index)
            distance.add_key(frame,focus_cm,interpolation=how)
            iris.add_key(frame,aperture,interpolation=how)
        cuts = seq.add_track(u.MovieSceneCameraCutTrack)
        cut = cuts.add_section()
        cut.set_range(0,END)
        cut.set_camera_binding_id(seq.get_binding_id(rig))
        assert cut.get_end_frame()==END
        mix=lib.load_asset("/Game/Astra/Sound/LastTrainMix")
        assert isinstance(mix,u.SoundWave)
        audio=seq.add_track(u.MovieSceneAudioTrack)
        sound=audio.add_section()
        sound.set_sound(mix)
        sound.set_looping(False)
        # Keep the start in the mixer ahead of the picture by half a frame.
        ticks=seq.get_tick_resolution()
        sound.set_start_offset(u.FrameNumber(round(ticks.numerator/(2*RATE*ticks.denominator))))
        sound.set_range(0,END)
        assert sound.get_end_frame()==END
    finally:
        actors.destroy_actor(camera)

    assert lib.save_loaded_asset(seq,False)
    u.log(f"ASTRA_FILM {path} {END} frames at {RATE} fps with {len(MARKS)} marks")
