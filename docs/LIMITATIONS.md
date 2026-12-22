# Limitations

## CF-3: virtual disk only, no physical SSD tested

This project's entire disk-level analysis (Phase C: E-039 through E-047, and any
later CF-4/CF-5 work) runs against a VirtualBox VDI virtual disk, never a physical
SSD. This section states what that does and does not limit, per CF-3's requirement
("document this as a limitation and justify why the virtual-disk results are still
informative, or are only suggestive").

### What the virtual-disk mechanism actually tests (and why it's real, not simulated)

VirtualBox's TRIM pass-through is not an emulated approximation invented for this
project -- it is a documented, real mechanism, present since VirtualBox 4.2
("Storage: implemented support for discarding unused image blocks through TRIM for
SATA and IDE and UNMAP for SCSI when using VDI images" -- Oracle's own VirtualBox
storage documentation, docs.oracle.com/en/virtualization/virtualbox). Marking the
virtual disk `--nonrotational on` tells the guest OS it is talking to an SSD (which
is what makes Windows issue TRIM at all, confirmed in this project via `fsutil
behavior query DisableDeleteNotify`, D-014/E-047); `--discard on` is what actually
propagates a received guest TRIM command into punching a hole in the host's `.vdi`
file. With `--discard off` (VirtualBox's default), guest-side TRIM is a genuine
no-op at the host file layer -- this project's TRIM-off baseline (D-014, all of
E-039 through E-046) reflects a real, correctly-configured "TRIM not reaching
storage" condition, not an accident of the virtualization layer being unable to
support TRIM at all. E-047's TRIM-on test is the same mechanism with `--discard`
flipped on, independently confirmed via VBoxManage's machine-readable output. So
**the OS-to-storage TRIM notification pathway itself is faithfully tested here** --
this is real Windows behavior, issuing a real ATA command, received and acted on by
a real (if virtual) storage layer.

### What it does NOT test: SSD-firmware-level background garbage collection

What the virtual disk cannot represent is a physical SSD controller's own internal,
asynchronous garbage collection and wear-leveling firmware -- behavior published
forensic research treats as a separate, often more aggressive and less predictable
mechanism than host-issued TRIM alone:

- Bell & Boddington (2010, *Solid State Drives: The Beginning of the End for Current
  Practice in Digital Forensic Discovery?*, Journal of Digital Forensics, Security
  and Law) found that a physical SSD's garbage-collection routines could purge
  deleted data even where investigators had taken care to isolate the drive from
  explicit delete/TRIM commands -- firmware can continue this process whenever the
  drive has power, independent of the host OS. The equivalent VirtualBox mechanism
  used here (hole-punching a `.vdi` on receipt of a TRIM command) is deterministic
  and synchronous: it has no analogous "continues working in the background, even
  without a new command" behavior.
- Hadi, Ullah & Harris (2023, arXiv:2307.10192, *SSD Forensic: Evidence Generation
  And Forensic Research On Solid State Drives Using Trim Analysis*) and the
  practitioner literature it surveys (Forensic Focus's 2012/2014 SSD-forensics
  articles) both describe garbage-collection aggressiveness as varying by
  manufacturer, controller, and firmware version -- i.e. a property of real hardware
  this project's virtual disk cannot vary or represent at all, since VirtualBox's
  own hole-punch mechanism is uniform regardless of what "physical" disk backs the
  host file.
- A 2023 AUT (Auckland University of Technology) master's thesis, *A Study on the
  Impact of TRIM and Garbage Collection on Forensic Data Recoverability of SSDs at
  Varying Time and Disk Usage Levels* (Nisbet, supervisor; openrepository.aut.ac.nz),
  studies exactly the interaction this project's own M0-M3 timing axis and E-047's
  TRIM axis gesture at -- recoverability as a function of elapsed time AND disk
  usage level on real SSD hardware -- and finds both factors matter independently.
  This project's virtual-disk results cannot be assumed to generalize to that same
  interaction on physical hardware without further work; CF-1's elapsed-time axis
  (M0-M3) and CF's TRIM axis (E-047) have so far only been tested separately, not
  as a joint real-hardware matrix.

### Net assessment: suggestive, not representative, and the direction of the gap is uncertain

E-047's finding (freshly-cleared evidence unrecoverable almost immediately once TRIM
is on) already shows a severe, fast effect from the OS-to-storage pathway alone.
Published research on real SSDs shows firmware-level garbage collection can be
**more** aggressive than host TRIM alone (Bell & Boddington's drives lost data
despite the host never issuing an explicit TRIM) -- meaning a physical SSD might
show recovery collapsing at least as fast as E-047 found, possibly faster, or via
different conditions (power-on time rather than TRIM-command timing). It is also
possible, per the literature's own emphasis on manufacturer-dependent variance, that
a different controller shows meaningfully slower or less complete destruction than
VirtualBox's synchronous hole-punch model. **This project's virtual-disk results
should be read as evidence that TRIM-pathway configuration matters a great deal to
disk-level anti-forensic residue, not as a quantitative prediction of what any
specific physical SSD would show.** A physical-SSD comparison (CF-3's original,
unmet "if available" clause) would be needed to narrow this uncertainty, and is
recommended as future work rather than attempted here, consistent with this
project's lab-environment constraints (`docs/LAB_ENVIRONMENT.md`).

### Sources
- Oracle VirtualBox 7.1 User Manual, "Virtual Storage," docs.oracle.com/en/virtualization/virtualbox/7.1/user/storage.html
- VirtualBox bug tracker #11092 (TRIM/UNMAP VDI hole-punching, confirms the mechanism's introduction and behavior)
- G. B. Bell and R. Boddington, "Solid State Drives: The Beginning of the End for Current Practice in Digital Forensic Discovery?", Journal of Digital Forensics, Security and Law, 2010
- H. J. Hadi, I. Ullah, S. Harris, "SSD Forensic: Evidence Generation And Forensic Research On Solid State Drives Using Trim Analysis", arXiv:2307.10192, 2023
- Forensic Focus, "Recovering Evidence from SSD Drives in 2014: Understanding TRIM, Garbage Collection and Exclusions", forensicfocus.com
- AUT (Auckland University of Technology) master's thesis, "A Study on the Impact of TRIM and Garbage Collection on Forensic Data Recoverability of SSDs at Varying Time and Disk Usage Levels", openrepository.aut.ac.nz (supervisor: A. Nisbet)

**Advisor review status**: drafted by the Advisor (Claude, chat) this session;
CF-3's own done-when criterion requires "Advisor has reviewed and accepted the
framing" -- since the Advisor is the one drafting it here, this still needs
independent review (student and/or human advisor) before being treated as formally
accepted, not just self-certified.
