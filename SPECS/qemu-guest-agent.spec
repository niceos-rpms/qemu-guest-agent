%global debug_package %{nil}

Name:           qemu-guest-agent
Version:        10.1.0
Release:        1%{?dist}
Summary:        QEMU guest operating system agent (qemu-guest-agent)
Summary(ru):    Агент гостевой ОС для QEMU (qemu-guest-agent)
License:        GPL-2.0-only
URL:            https://www.qemu.org
Source0:        https://download.qemu.org/qemu-%{version}.tar.xz

# RU: Локальные служебные файлы (положите их в SOURCES/).
# EN: Local service files (place them in SOURCES/).
Source10:       qemu-guest-agent.service
Source11:       99-qemu-guest-agent.rules
Source17:       qemu-ga.sysconfig

Packager:       NICE SOFT GROUP LLC (ООО "НАЙС СОФТ ГРУПП") 5024245440 <niceos@ncsgp.ru>
Vendor:         NiceSOFT
Distribution:   NiceOS.Core
BugURL:         https://bugs.niceos.ru/
VCS:            https://specs.niceos.ru/rmps/%{name}

# RU: Необходимые зависимости для сборки только агента (без system/user эмуляторов, GUI и т.п.).
# EN: Build dependencies for the agent only (no system/user emulators, GUI, etc.).
BuildRequires:  gcc
BuildRequires:  glib2-devel
#BuildRequires: libudev-devel
BuildRequires:  libcap-ng-devel
BuildRequires:  make
BuildRequires:  ninja-build
BuildRequires:  pam-devel
BuildRequires:  python3-devel

# RU: Для корректной регистрации systemd-юнита при установке/обновлении/удалении.
# EN: For proper systemd unit registration on install/upgrade/removal.
Requires(post):   systemd
Requires(preun):  systemd
Requires(postun): systemd

%description
qemu-guest-agent is a service that runs inside a guest OS and communicates with
the QEMU/KVM host via the virtio-serial channel "org.qemu.guest_agent.0". It
provides guest integration operations such as fsfreeze/thaw, guest information
reporting, coordinated shutdown, and more.

%description -l ru
qemu-guest-agent — это служба, запускаемая внутри гостевой ОС и
взаимодействующая с гипервизором QEMU/KVM через virtio-serial канал
«org.qemu.guest_agent.0». Агент предоставляет операции интеграции:
fsfreeze/thaw, передачу сведений о госте, мягкое завершение работы и т.п.

%prep
%autosetup -p1 -n qemu-%{version}

%build
# RU: Явно отключаем сборку ivshmem (межпроцессное разделяемое ОЗУ) — агенту не нужно.
# EN: Explicitly disable ivshmem build (shared memory device) — not needed for the agent.
sed -i 's#ivshmem=yes#ivshmem=no#g' configure

mkdir build
cd build

# RU: ВНИМАНИЕ: configure включает --enable-libudev, при этом libudev-devel закомментирован.
# RU: Оставлено без изменений во избежание изменения зависимостей (правило 0).
# EN: WARNING: configure uses --enable-libudev while libudev-devel is commented out.
# EN: Kept unchanged to avoid altering dependencies (rule 0).
sh ../configure \
    --prefix="%{_prefix}" \
    --libdir="%{_libdir}" \
    --datadir="%{_datadir}" \
    --sysconfdir="%{_sysconfdir}" \
    --localstatedir="%{_localstatedir}" \
    --libexecdir="%{_libexecdir}" \
    --disable-system \
    --disable-linux-user \
    --disable-bsd-user \
    --disable-user \
    --disable-tools \
    --disable-tcg \
    --disable-docs \
    --disable-opengl \
    --disable-gtk \
    --disable-curses \
    --disable-sdl \
    --disable-vnc \
    --disable-virtfs \
    --disable-glusterfs \
    --disable-libnfs \
    --disable-libiscsi \
    --disable-rbd \
    --disable-gnutls \
    --disable-nettle \
    --disable-gcrypt \
    --disable-libssh \
    --disable-slirp \
    --disable-sdl-image \
    --disable-vte \
    --disable-xkbcommon \
    --disable-vvfat \
    --disable-dmg \
    --disable-qcow1 \
    --disable-qed \
    --disable-parallels \
    --disable-snappy \
    --disable-lzo \
    --disable-lzfse \
    --disable-seccomp \
    --disable-selinux \
    --disable-cap-ng \
    --disable-libpmem \
    --disable-mpath \
    --disable-rdma \
    --disable-virglrenderer \
    --disable-spice \
    --disable-usb-redir \
    --disable-libusb \
    --disable-vhost-kernel \
    --disable-vhost-net \
    --disable-vhost-user \
    --disable-vhost-crypto \
    --disable-crypto-afalg \
    --disable-numa \
    --disable-fdt \
    --disable-iconv \
    --disable-kvm \
    --disable-xen \
    --disable-xen-pci-passthrough \
    --disable-hvf \
    --disable-whpx \
    --without-default-devices \
    --enable-guest-agent \
    --enable-libudev \
    --enable-auth-pam

# RU: Собираем бинарь агента.
# EN: Build the guest agent binary.
%make_build qga/qemu-ga

%install
# RU: Устанавливаем сам бинарь агента.
# EN: Install the guest agent binary.
install -D -p -m 0755 build/qga/qemu-ga %{buildroot}%{_bindir}/qemu-ga

# RU: Устанавливаем systemd unit и udev-правило из SOURCES.
# EN: Install systemd unit and udev rule from SOURCES.
install -D -m 0644 %{SOURCE10} %{buildroot}%{_unitdir}/qemu-guest-agent.service
install -D -m 0644 %{SOURCE11} %{buildroot}%{_udevrulesdir}/99-qemu-guest-agent.rules

# RU: Sysconfig для параметров запуска (EnvironmentFile).
# EN: Sysconfig for runtime parameters (EnvironmentFile).
install -D -m 0644 %{SOURCE17} %{buildroot}%{_sysconfdir}/sysconfig/qemu-ga

# RU: Хуки fsfreeze из исходников QEMU — нужны для snapshot/backup операций.
# EN: fsfreeze hooks from QEMU sources — needed for snapshot/backup operations.
install -d %{buildroot}%{_sysconfdir}/qemu-ga/fsfreeze-hook.d
install -p scripts/qemu-guest-agent/fsfreeze-hook %{buildroot}%{_sysconfdir}/qemu-ga/fsfreeze-hook
install -d %{buildroot}%{_datadir}/qemu/qemu-ga/fsfreeze-hook.d
install -p -m 0644 scripts/qemu-guest-agent/fsfreeze-hook.d/*.sample \
    %{buildroot}%{_datadir}/qemu/qemu-ga/fsfreeze-hook.d/

# RU: Каталог для логов агента.
# EN: Log directory for the agent.
install -d %{buildroot}%{_localstatedir}/log/qemu-ga

# RU: Документация (лицензия и README).
# EN: Documentation (license and README).
install -D -p -m 0644 COPYING %{buildroot}%{_docdir}/%{name}/COPYING
install -D -p -m 0644 README.rst %{buildroot}%{_docdir}/%{name}/README.rst

# RU: Удаляем ненужные графические иконки/desktop-файлы (если вдруг подтянулись).
# EN: Remove unnecessary graphical icons/desktop files (if they got pulled in).
find %{buildroot} \( -name '*.png' -o -name '*.bmp' -o -name '*.svg' -o -name 'qemu.desktop' \) -delete

%check
# RU: Опциональная проверка: убеждаемся, что «тяжёлые» системные бинарники не попали в пакет.
# EN: Optional check: ensure that heavy system binaries did not leak into the package.
%if 0%{?with_check}
test -e %{buildroot}%{_bindir}/qemu-system-x86_64 && { echo "ERROR: system targets leaked into qemu-guest-agent"; exit 1; } || :
test -e %{buildroot}%{_bindir}/qemu-vmsr-helper && { echo "ERROR: qemu-vmsr-helper leaked into qemu-guest-agent"; exit 1; } || :
%endif

%post
%systemd_post qemu-guest-agent.service

%preun
%systemd_preun qemu-guest-agent.service

%postun
%systemd_postun_with_restart qemu-guest-agent.service

%files
%defattr(-,root,root)
%license %{_docdir}/%{name}/COPYING
%doc %{_docdir}/%{name}/README.rst

%{_bindir}/qemu-ga
%{_unitdir}/qemu-guest-agent.service
%{_udevrulesdir}/99-qemu-guest-agent.rules

%config(noreplace) %{_sysconfdir}/sysconfig/qemu-ga

%dir %{_sysconfdir}/qemu-ga
%config(noreplace) %{_sysconfdir}/qemu-ga/fsfreeze-hook
%dir %{_sysconfdir}/qemu-ga/fsfreeze-hook.d

%{_datadir}/qemu/qemu-ga
%dir %{_localstatedir}/log/qemu-ga

%changelog
* Sun Jan 11 2026 NiceOS Team <niceos@ncsgp.ru> - 10.1.0-1
- Initial build for NiceOS (Первая сборка для НАЙС.ОС)
