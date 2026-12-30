#!/usr/bin/env python3
# -*- coding: utf-8 -*-

#
# SPDX-License-Identifier: GPL-3.0
#
# GNU Radio Python Flow Graph
# Title: ERSA | Lab 05 | BPSK and QPSK constellations
# Author: ERSA, adapted from the SDR Lab starter
# Description: Two mappings and matched-filter sampling, entirely offline.
# GNU Radio version: 3.10.12.0

from PyQt5 import Qt
from gnuradio import qtgui
from gnuradio import blocks
import numpy
from gnuradio import digital
from gnuradio import filter
from gnuradio.filter import firdes
from gnuradio import gr
from gnuradio.fft import window
import sys
import signal
from PyQt5 import Qt
from argparse import ArgumentParser
from gnuradio.eng_arg import eng_float, intx
from gnuradio import eng_notation
import math
import sip
import threading



class lab05_sim_const(gr.top_block, Qt.QWidget):

    def __init__(self):
        gr.top_block.__init__(self, "ERSA | Lab 05 | BPSK and QPSK constellations", catch_exceptions=True)
        Qt.QWidget.__init__(self)
        self.setWindowTitle("ERSA | Lab 05 | BPSK and QPSK constellations")
        qtgui.util.check_set_qss()
        try:
            self.setWindowIcon(Qt.QIcon.fromTheme('gnuradio-grc'))
        except BaseException as exc:
            print(f"Qt GUI: Could not set Icon: {str(exc)}", file=sys.stderr)
        self.top_scroll_layout = Qt.QVBoxLayout()
        self.setLayout(self.top_scroll_layout)
        self.top_scroll = Qt.QScrollArea()
        self.top_scroll.setFrameStyle(Qt.QFrame.NoFrame)
        self.top_scroll_layout.addWidget(self.top_scroll)
        self.top_scroll.setWidgetResizable(True)
        self.top_widget = Qt.QWidget()
        self.top_scroll.setWidget(self.top_widget)
        self.top_layout = Qt.QVBoxLayout(self.top_widget)
        self.top_grid_layout = Qt.QGridLayout()
        self.top_layout.addLayout(self.top_grid_layout)

        self.settings = Qt.QSettings("gnuradio/flowgraphs", "lab05_sim_const")

        try:
            geometry = self.settings.value("geometry")
            if geometry:
                self.restoreGeometry(geometry)
        except BaseException as exc:
            print(f"Qt GUI: Could not restore geometry: {str(exc)}", file=sys.stderr)
        self.flowgraph_started = threading.Event()

        ##################################################
        # Variables
        ##################################################
        self.sps = sps = 4
        self.span = span = 11
        self.samp_rate = samp_rate = 400000
        self.qpsk_obj = qpsk_obj = digital.constellation_qpsk().base()
        self.bpsk_obj = bpsk_obj = digital.constellation_bpsk().base()
        self.alpha = alpha = 0.35

        ##################################################
        # Blocks
        ##################################################

        self.throttle_qpsk = blocks.throttle( gr.sizeof_char*1, (samp_rate/sps), True, 0 if "time" == "auto" else max( int(float(0.025) * (samp_rate/sps)) if "time" == "time" else int(0.025), 1) )
        self.throttle_mod_b = blocks.throttle( gr.sizeof_char*1, (samp_rate/(sps*8)), True, 0 if "time" == "auto" else max( int(float(0.025) * (samp_rate/(sps*8))) if "time" == "time" else int(0.025), 1) )
        self.throttle_mod = blocks.throttle( gr.sizeof_char*1, (samp_rate/(sps*4)), True, 0 if "time" == "auto" else max( int(float(0.025) * (samp_rate/(sps*4))) if "time" == "time" else int(0.025), 1) )
        self.throttle_bpsk = blocks.throttle( gr.sizeof_char*1, (samp_rate/sps), True, 0 if "time" == "auto" else max( int(float(0.025) * (samp_rate/sps)) if "time" == "time" else int(0.025), 1) )
        self.symbol_sampler_b = blocks.keep_one_in_n(gr.sizeof_gr_complex*1, sps)
        self.symbol_sampler = blocks.keep_one_in_n(gr.sizeof_gr_complex*1, sps)
        self.rrc_rx_b = filter.fir_filter_ccf(
            1,
            firdes.root_raised_cosine(
                1,
                samp_rate,
                (samp_rate/sps),
                alpha,
                ((span+1)*sps + 1)))
        self.rrc_rx = filter.fir_filter_ccf(
            1,
            firdes.root_raised_cosine(
                1,
                samp_rate,
                (samp_rate/sps),
                alpha,
                ((span+1)*sps + 1)))
        self.rand_qpsk = blocks.vector_source_b(list(map(int, numpy.random.randint(0, 4, 1024))), True)
        self.rand_bytes_b = blocks.vector_source_b(list(map(int, numpy.random.randint(0, 256, 1024))), True)
        self.rand_bytes = blocks.vector_source_b(list(map(int, numpy.random.randint(0, 256, 1024))), True)
        self.rand_bpsk = blocks.vector_source_b(list(map(int, numpy.random.randint(0, 2, 1024))), True)
        self.map_qpsk = digital.chunks_to_symbols_bc([1, 1j, -1, -1j], 1)
        self.map_bpsk = digital.chunks_to_symbols_bc([-1, 1], 1)
        self.const_qpsk = qtgui.const_sink_c(
            1024, #size
            "QPSK | Direct symbols", #name
            1, #number of inputs
            None # parent
        )
        self.const_qpsk.set_update_time(0.10)
        self.const_qpsk.set_y_axis((-1.5), 1.5)
        self.const_qpsk.set_x_axis((-1.5), 1.5)
        self.const_qpsk.set_trigger_mode(qtgui.TRIG_MODE_FREE, qtgui.TRIG_SLOPE_POS, 0.0, 0, "")
        self.const_qpsk.enable_autoscale(False)
        self.const_qpsk.enable_grid(True)
        self.const_qpsk.enable_axis_labels(True)

        self.const_qpsk.disable_legend()

        labels = ['', '', '', '', '',
            '', '', '', '', '']
        widths = [2, 1, 1, 1, 1,
            1, 1, 1, 1, 1]
        colors = ["dark blue", "red", "green", "black", "cyan",
            "magenta", "yellow", "dark red", "dark green", "dark blue"]
        styles = [0, 0, 0, 0, 0,
            0, 0, 0, 0, 0]
        markers = [0, 0, 0, 0, 0,
            0, 0, 0, 0, 0]
        alphas = [1.0, 1.0, 1.0, 1.0, 1.0,
            1.0, 1.0, 1.0, 1.0, 1.0]

        for i in range(1):
            if len(labels[i]) == 0:
                self.const_qpsk.set_line_label(i, "Data {0}".format(i))
            else:
                self.const_qpsk.set_line_label(i, labels[i])
            self.const_qpsk.set_line_width(i, widths[i])
            self.const_qpsk.set_line_color(i, colors[i])
            self.const_qpsk.set_line_style(i, styles[i])
            self.const_qpsk.set_line_marker(i, markers[i])
            self.const_qpsk.set_line_alpha(i, alphas[i])

        self._const_qpsk_win = sip.wrapinstance(self.const_qpsk.qwidget(), Qt.QWidget)
        self.top_grid_layout.addWidget(self._const_qpsk_win, 1, 0, 1, 1)
        for r in range(1, 2):
            self.top_grid_layout.setRowStretch(r, 1)
        for c in range(0, 1):
            self.top_grid_layout.setColumnStretch(c, 1)
        self.const_mod_raw_b = qtgui.const_sink_c(
            1024, #size
            "BPSK | TX pulse shaping", #name
            1, #number of inputs
            None # parent
        )
        self.const_mod_raw_b.set_update_time(0.10)
        self.const_mod_raw_b.set_y_axis((-2), 2)
        self.const_mod_raw_b.set_x_axis((-2), 2)
        self.const_mod_raw_b.set_trigger_mode(qtgui.TRIG_MODE_FREE, qtgui.TRIG_SLOPE_POS, 0.0, 0, "")
        self.const_mod_raw_b.enable_autoscale(False)
        self.const_mod_raw_b.enable_grid(True)
        self.const_mod_raw_b.enable_axis_labels(True)

        self.const_mod_raw_b.disable_legend()

        labels = ['', '', '', '', '',
            '', '', '', '', '']
        widths = [1, 1, 1, 1, 1,
            1, 1, 1, 1, 1]
        colors = ["blue", "red", "green", "black", "cyan",
            "magenta", "yellow", "dark red", "dark green", "dark blue"]
        styles = [0, 0, 0, 0, 0,
            0, 0, 0, 0, 0]
        markers = [0, 0, 0, 0, 0,
            0, 0, 0, 0, 0]
        alphas = [1.0, 1.0, 1.0, 1.0, 1.0,
            1.0, 1.0, 1.0, 1.0, 1.0]

        for i in range(1):
            if len(labels[i]) == 0:
                self.const_mod_raw_b.set_line_label(i, "Data {0}".format(i))
            else:
                self.const_mod_raw_b.set_line_label(i, labels[i])
            self.const_mod_raw_b.set_line_width(i, widths[i])
            self.const_mod_raw_b.set_line_color(i, colors[i])
            self.const_mod_raw_b.set_line_style(i, styles[i])
            self.const_mod_raw_b.set_line_marker(i, markers[i])
            self.const_mod_raw_b.set_line_alpha(i, alphas[i])

        self._const_mod_raw_b_win = sip.wrapinstance(self.const_mod_raw_b.qwidget(), Qt.QWidget)
        self.top_grid_layout.addWidget(self._const_mod_raw_b_win, 0, 1, 1, 1)
        for r in range(0, 1):
            self.top_grid_layout.setRowStretch(r, 1)
        for c in range(1, 2):
            self.top_grid_layout.setColumnStretch(c, 1)
        self.const_mod_raw = qtgui.const_sink_c(
            1024, #size
            "QPSK | TX pulse shaping", #name
            1, #number of inputs
            None # parent
        )
        self.const_mod_raw.set_update_time(0.10)
        self.const_mod_raw.set_y_axis((-3.3), 3.3)
        self.const_mod_raw.set_x_axis((-3.3), 3.3)
        self.const_mod_raw.set_trigger_mode(qtgui.TRIG_MODE_FREE, qtgui.TRIG_SLOPE_POS, 0.0, 0, "")
        self.const_mod_raw.enable_autoscale(False)
        self.const_mod_raw.enable_grid(True)
        self.const_mod_raw.enable_axis_labels(True)

        self.const_mod_raw.disable_legend()

        labels = ['', '', '', '', '',
            '', '', '', '', '']
        widths = [1, 1, 1, 1, 1,
            1, 1, 1, 1, 1]
        colors = ["blue", "red", "green", "black", "cyan",
            "magenta", "yellow", "dark red", "dark green", "dark blue"]
        styles = [0, 0, 0, 0, 0,
            0, 0, 0, 0, 0]
        markers = [0, 0, 0, 0, 0,
            0, 0, 0, 0, 0]
        alphas = [1.0, 1.0, 1.0, 1.0, 1.0,
            1.0, 1.0, 1.0, 1.0, 1.0]

        for i in range(1):
            if len(labels[i]) == 0:
                self.const_mod_raw.set_line_label(i, "Data {0}".format(i))
            else:
                self.const_mod_raw.set_line_label(i, labels[i])
            self.const_mod_raw.set_line_width(i, widths[i])
            self.const_mod_raw.set_line_color(i, colors[i])
            self.const_mod_raw.set_line_style(i, styles[i])
            self.const_mod_raw.set_line_marker(i, markers[i])
            self.const_mod_raw.set_line_alpha(i, alphas[i])

        self._const_mod_raw_win = sip.wrapinstance(self.const_mod_raw.qwidget(), Qt.QWidget)
        self.top_grid_layout.addWidget(self._const_mod_raw_win, 1, 1, 1, 1)
        for r in range(1, 2):
            self.top_grid_layout.setRowStretch(r, 1)
        for c in range(1, 2):
            self.top_grid_layout.setColumnStretch(c, 1)
        self.const_mod_fixed_b = qtgui.const_sink_c(
            1024, #size
            "BPSK | Matched + sampled", #name
            1, #number of inputs
            None # parent
        )
        self.const_mod_fixed_b.set_update_time(0.10)
        self.const_mod_fixed_b.set_y_axis((-2), 2)
        self.const_mod_fixed_b.set_x_axis((-2), 2)
        self.const_mod_fixed_b.set_trigger_mode(qtgui.TRIG_MODE_FREE, qtgui.TRIG_SLOPE_POS, 0.0, 0, "")
        self.const_mod_fixed_b.enable_autoscale(False)
        self.const_mod_fixed_b.enable_grid(True)
        self.const_mod_fixed_b.enable_axis_labels(True)

        self.const_mod_fixed_b.disable_legend()

        labels = ['', '', '', '', '',
            '', '', '', '', '']
        widths = [2, 1, 1, 1, 1,
            1, 1, 1, 1, 1]
        colors = ["dark green", "red", "green", "black", "cyan",
            "magenta", "yellow", "dark red", "dark green", "dark blue"]
        styles = [0, 0, 0, 0, 0,
            0, 0, 0, 0, 0]
        markers = [0, 0, 0, 0, 0,
            0, 0, 0, 0, 0]
        alphas = [1.0, 1.0, 1.0, 1.0, 1.0,
            1.0, 1.0, 1.0, 1.0, 1.0]

        for i in range(1):
            if len(labels[i]) == 0:
                self.const_mod_fixed_b.set_line_label(i, "Data {0}".format(i))
            else:
                self.const_mod_fixed_b.set_line_label(i, labels[i])
            self.const_mod_fixed_b.set_line_width(i, widths[i])
            self.const_mod_fixed_b.set_line_color(i, colors[i])
            self.const_mod_fixed_b.set_line_style(i, styles[i])
            self.const_mod_fixed_b.set_line_marker(i, markers[i])
            self.const_mod_fixed_b.set_line_alpha(i, alphas[i])

        self._const_mod_fixed_b_win = sip.wrapinstance(self.const_mod_fixed_b.qwidget(), Qt.QWidget)
        self.top_grid_layout.addWidget(self._const_mod_fixed_b_win, 0, 2, 1, 1)
        for r in range(0, 1):
            self.top_grid_layout.setRowStretch(r, 1)
        for c in range(2, 3):
            self.top_grid_layout.setColumnStretch(c, 1)
        self.const_mod_fixed = qtgui.const_sink_c(
            1024, #size
            "QPSK | Matched + sampled", #name
            1, #number of inputs
            None # parent
        )
        self.const_mod_fixed.set_update_time(0.10)
        self.const_mod_fixed.set_y_axis((-2), 2)
        self.const_mod_fixed.set_x_axis((-2), 2)
        self.const_mod_fixed.set_trigger_mode(qtgui.TRIG_MODE_FREE, qtgui.TRIG_SLOPE_POS, 0.0, 0, "")
        self.const_mod_fixed.enable_autoscale(False)
        self.const_mod_fixed.enable_grid(True)
        self.const_mod_fixed.enable_axis_labels(True)

        self.const_mod_fixed.disable_legend()

        labels = ['', '', '', '', '',
            '', '', '', '', '']
        widths = [2, 1, 1, 1, 1,
            1, 1, 1, 1, 1]
        colors = ["dark green", "red", "green", "black", "cyan",
            "magenta", "yellow", "dark red", "dark green", "dark blue"]
        styles = [0, 0, 0, 0, 0,
            0, 0, 0, 0, 0]
        markers = [0, 0, 0, 0, 0,
            0, 0, 0, 0, 0]
        alphas = [1.0, 1.0, 1.0, 1.0, 1.0,
            1.0, 1.0, 1.0, 1.0, 1.0]

        for i in range(1):
            if len(labels[i]) == 0:
                self.const_mod_fixed.set_line_label(i, "Data {0}".format(i))
            else:
                self.const_mod_fixed.set_line_label(i, labels[i])
            self.const_mod_fixed.set_line_width(i, widths[i])
            self.const_mod_fixed.set_line_color(i, colors[i])
            self.const_mod_fixed.set_line_style(i, styles[i])
            self.const_mod_fixed.set_line_marker(i, markers[i])
            self.const_mod_fixed.set_line_alpha(i, alphas[i])

        self._const_mod_fixed_win = sip.wrapinstance(self.const_mod_fixed.qwidget(), Qt.QWidget)
        self.top_grid_layout.addWidget(self._const_mod_fixed_win, 1, 2, 1, 1)
        for r in range(1, 2):
            self.top_grid_layout.setRowStretch(r, 1)
        for c in range(2, 3):
            self.top_grid_layout.setColumnStretch(c, 1)
        self.const_mod_b = digital.generic_mod(
            constellation=bpsk_obj,
            differential=False,
            samples_per_symbol=sps,
            pre_diff_code=True,
            excess_bw=alpha,
            verbose=False,
            log=False,
            truncate=True)
        self.const_mod = digital.generic_mod(
            constellation=qpsk_obj,
            differential=False,
            samples_per_symbol=sps,
            pre_diff_code=True,
            excess_bw=alpha,
            verbose=False,
            log=False,
            truncate=True)
        self.const_bpsk = qtgui.const_sink_c(
            1024, #size
            "BPSK | Direct symbols", #name
            1, #number of inputs
            None # parent
        )
        self.const_bpsk.set_update_time(0.10)
        self.const_bpsk.set_y_axis((-1.5), 1.5)
        self.const_bpsk.set_x_axis((-1.5), 1.5)
        self.const_bpsk.set_trigger_mode(qtgui.TRIG_MODE_FREE, qtgui.TRIG_SLOPE_POS, 0.0, 0, "")
        self.const_bpsk.enable_autoscale(False)
        self.const_bpsk.enable_grid(True)
        self.const_bpsk.enable_axis_labels(True)

        self.const_bpsk.disable_legend()

        labels = ['', '', '', '', '',
            '', '', '', '', '']
        widths = [2, 1, 1, 1, 1,
            1, 1, 1, 1, 1]
        colors = ["dark blue", "red", "green", "black", "cyan",
            "magenta", "yellow", "dark red", "dark green", "dark blue"]
        styles = [0, 0, 0, 0, 0,
            0, 0, 0, 0, 0]
        markers = [0, 0, 0, 0, 0,
            0, 0, 0, 0, 0]
        alphas = [1.0, 1.0, 1.0, 1.0, 1.0,
            1.0, 1.0, 1.0, 1.0, 1.0]

        for i in range(1):
            if len(labels[i]) == 0:
                self.const_bpsk.set_line_label(i, "Data {0}".format(i))
            else:
                self.const_bpsk.set_line_label(i, labels[i])
            self.const_bpsk.set_line_width(i, widths[i])
            self.const_bpsk.set_line_color(i, colors[i])
            self.const_bpsk.set_line_style(i, styles[i])
            self.const_bpsk.set_line_marker(i, markers[i])
            self.const_bpsk.set_line_alpha(i, alphas[i])

        self._const_bpsk_win = sip.wrapinstance(self.const_bpsk.qwidget(), Qt.QWidget)
        self.top_grid_layout.addWidget(self._const_bpsk_win, 0, 0, 1, 1)
        for r in range(0, 1):
            self.top_grid_layout.setRowStretch(r, 1)
        for c in range(0, 1):
            self.top_grid_layout.setColumnStretch(c, 1)
        self.blocks_delay_0_b = blocks.delay(gr.sizeof_gr_complex*1, 1)
        self.blocks_delay_0 = blocks.delay(gr.sizeof_gr_complex*1, 1)


        ##################################################
        # Connections
        ##################################################
        self.connect((self.blocks_delay_0, 0), (self.symbol_sampler, 0))
        self.connect((self.blocks_delay_0_b, 0), (self.symbol_sampler_b, 0))
        self.connect((self.const_mod, 0), (self.const_mod_raw, 0))
        self.connect((self.const_mod, 0), (self.rrc_rx, 0))
        self.connect((self.const_mod_b, 0), (self.const_mod_raw_b, 0))
        self.connect((self.const_mod_b, 0), (self.rrc_rx_b, 0))
        self.connect((self.map_bpsk, 0), (self.const_bpsk, 0))
        self.connect((self.map_qpsk, 0), (self.const_qpsk, 0))
        self.connect((self.rand_bpsk, 0), (self.throttle_bpsk, 0))
        self.connect((self.rand_bytes, 0), (self.throttle_mod, 0))
        self.connect((self.rand_bytes_b, 0), (self.throttle_mod_b, 0))
        self.connect((self.rand_qpsk, 0), (self.throttle_qpsk, 0))
        self.connect((self.rrc_rx, 0), (self.blocks_delay_0, 0))
        self.connect((self.rrc_rx_b, 0), (self.blocks_delay_0_b, 0))
        self.connect((self.symbol_sampler, 0), (self.const_mod_fixed, 0))
        self.connect((self.symbol_sampler_b, 0), (self.const_mod_fixed_b, 0))
        self.connect((self.throttle_bpsk, 0), (self.map_bpsk, 0))
        self.connect((self.throttle_mod, 0), (self.const_mod, 0))
        self.connect((self.throttle_mod_b, 0), (self.const_mod_b, 0))
        self.connect((self.throttle_qpsk, 0), (self.map_qpsk, 0))


    def closeEvent(self, event):
        self.settings = Qt.QSettings("gnuradio/flowgraphs", "lab05_sim_const")
        self.settings.setValue("geometry", self.saveGeometry())
        self.stop()
        self.wait()

        event.accept()

    def get_sps(self):
        return self.sps

    def set_sps(self, sps):
        self.sps = sps
        self.rrc_rx.set_taps(firdes.root_raised_cosine(1, self.samp_rate, (self.samp_rate/self.sps), self.alpha, ((self.span+1)*self.sps + 1)))
        self.symbol_sampler.set_n(self.sps)
        self.throttle_bpsk.set_sample_rate((self.samp_rate/self.sps))
        self.throttle_mod.set_sample_rate((self.samp_rate/(self.sps*4)))
        self.throttle_qpsk.set_sample_rate((self.samp_rate/self.sps))
        self.throttle_mod_b.set_sample_rate((self.samp_rate/(self.sps*8)))
        self.rrc_rx_b.set_taps(firdes.root_raised_cosine(1, self.samp_rate, (self.samp_rate/self.sps), self.alpha, ((self.span+1)*self.sps + 1)))
        self.symbol_sampler_b.set_n(self.sps)

    def get_span(self):
        return self.span

    def set_span(self, span):
        self.span = span
        self.rrc_rx.set_taps(firdes.root_raised_cosine(1, self.samp_rate, (self.samp_rate/self.sps), self.alpha, ((self.span+1)*self.sps + 1)))
        self.rrc_rx_b.set_taps(firdes.root_raised_cosine(1, self.samp_rate, (self.samp_rate/self.sps), self.alpha, ((self.span+1)*self.sps + 1)))

    def get_samp_rate(self):
        return self.samp_rate

    def set_samp_rate(self, samp_rate):
        self.samp_rate = samp_rate
        self.rrc_rx.set_taps(firdes.root_raised_cosine(1, self.samp_rate, (self.samp_rate/self.sps), self.alpha, ((self.span+1)*self.sps + 1)))
        self.throttle_bpsk.set_sample_rate((self.samp_rate/self.sps))
        self.throttle_mod.set_sample_rate((self.samp_rate/(self.sps*4)))
        self.throttle_qpsk.set_sample_rate((self.samp_rate/self.sps))
        self.throttle_mod_b.set_sample_rate((self.samp_rate/(self.sps*8)))
        self.rrc_rx_b.set_taps(firdes.root_raised_cosine(1, self.samp_rate, (self.samp_rate/self.sps), self.alpha, ((self.span+1)*self.sps + 1)))

    def get_qpsk_obj(self):
        return self.qpsk_obj

    def set_qpsk_obj(self, qpsk_obj):
        self.qpsk_obj = qpsk_obj

    def get_bpsk_obj(self):
        return self.bpsk_obj

    def set_bpsk_obj(self, bpsk_obj):
        self.bpsk_obj = bpsk_obj

    def get_alpha(self):
        return self.alpha

    def set_alpha(self, alpha):
        self.alpha = alpha
        self.rrc_rx.set_taps(firdes.root_raised_cosine(1, self.samp_rate, (self.samp_rate/self.sps), self.alpha, ((self.span+1)*self.sps + 1)))
        self.rrc_rx_b.set_taps(firdes.root_raised_cosine(1, self.samp_rate, (self.samp_rate/self.sps), self.alpha, ((self.span+1)*self.sps + 1)))




def main(top_block_cls=lab05_sim_const, options=None):

    qapp = Qt.QApplication(sys.argv)

    tb = top_block_cls()

    tb.start()
    tb.flowgraph_started.set()

    tb.show()

    def sig_handler(sig=None, frame=None):
        tb.stop()
        tb.wait()

        Qt.QApplication.quit()

    signal.signal(signal.SIGINT, sig_handler)
    signal.signal(signal.SIGTERM, sig_handler)

    timer = Qt.QTimer()
    timer.start(500)
    timer.timeout.connect(lambda: None)

    qapp.exec_()

if __name__ == '__main__':
    main()
